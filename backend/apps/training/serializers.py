from typing import Any

from django.utils.translation import gettext_lazy as _
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from apps.resources.models import Location
from apps.resources.serializers import AthleteLocationField

from .models import PlannedSession, PlanPhase, PrescribedExercise, TrainingPlan
from .prescriptions import PARAMETERS_SCHEMA, clean_prescription


END_BEFORE_START = _("The end date cannot be before the start date.")


def validate_period(starts_on, ends_on, *, container, contents):
    """Check a period of inclusive dates against what contains it and what it contains."""
    if ends_on < starts_on:
        raise serializers.ValidationError({"ends_on": END_BEFORE_START})

    errors: dict[str, Any] = {}
    if container is not None:
        message = _("The phase must be within %(name)s (%(starts_on)s to %(ends_on)s).") % {
            "name": container.name,
            "starts_on": container.starts_on.isoformat(),
            "ends_on": container.ends_on.isoformat(),
        }
        if not container.starts_on <= starts_on <= container.ends_on:
            errors["starts_on"] = message
        if not container.starts_on <= ends_on <= container.ends_on:
            errors["ends_on"] = message
    if contents is not None:
        left_out = _("These dates leave out phases that it contains.")
        if contents.filter(starts_on__lt=starts_on).exists():
            errors.setdefault("starts_on", left_out)
        if contents.filter(ends_on__gt=ends_on).exists():
            errors.setdefault("ends_on", left_out)
    if errors:
        raise serializers.ValidationError(errors)


class TrainingPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrainingPlan
        fields = [
            "id",
            "owner",
            "name",
            "description",
            "starts_on",
            "ends_on",
            "status",
            "origin",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "owner",
            "status",
            "origin",
            "created_at",
            "updated_at",
        ]
        extra_kwargs = {
            "starts_on": {"help_text": "First civil date of the plan."},
            "ends_on": {"help_text": "Last civil date of the plan, inclusive."},
            "status": {
                "help_text": "Plans start as draft. Activating one archives the active one."
            },
            "origin": {
                "help_text": "How the plan was created: by hand, from a template or by AI."
            },
        }

    def validate(self, attrs):
        starts_on = attrs.get("starts_on", getattr(self.instance, "starts_on", None))
        ends_on = attrs.get("ends_on", getattr(self.instance, "ends_on", None))
        validate_period(
            starts_on,
            ends_on,
            container=None,
            contents=self.instance.phases.all() if self.instance else None,
        )
        if self.instance is not None:
            self.validate_sessions_fit(self.instance.sessions, starts_on, ends_on)
        return attrs

    def validate_sessions_fit(self, sessions, starts_on, ends_on):
        left_out = _("These dates leave out planned sessions.")
        errors = {}
        if sessions.filter(date__lt=starts_on).exists():
            errors["starts_on"] = left_out
        if sessions.filter(date__gt=ends_on).exists():
            errors["ends_on"] = left_out
        if errors:
            raise serializers.ValidationError(errors)


class PlanPhaseParentField(serializers.PrimaryKeyRelatedField):
    """Accept only phases of the plan in the URL."""

    def get_queryset(self):
        plan = self.context.get("plan")
        if plan is None:
            return PlanPhase.objects.none()
        return PlanPhase.objects.filter(plan=plan)


class PlanPhaseSerializer(serializers.ModelSerializer):
    """Needs the plan, locked when writing, in the context."""

    # DRF collects declared fields, so this does not replace Field.parent.
    parent = PlanPhaseParentField(  # type: ignore[assignment]
        queryset=PlanPhase.objects.none(),
        required=False,
        allow_null=True,
        help_text="Phase that contains it: a macrocycle for mesocycles and a mesocycle "
        "for microcycles. Null for macrocycles.",
    )

    class Meta:
        model = PlanPhase
        fields = [
            "id",
            "plan",
            "parent",
            "type",
            "name",
            "description",
            "starts_on",
            "ends_on",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "plan", "created_at", "updated_at"]
        extra_kwargs = {
            "type": {"help_text": "It cannot change after the phase is created."},
            "starts_on": {
                "help_text": "First civil date, within the phase or plan that contains it."
            },
            "ends_on": {
                "help_text": "Last civil date, inclusive. Phases with the same parent "
                "cannot share dates."
            },
        }

    def validate_type(self, phase_type):
        if self.instance is not None and phase_type != self.instance.type:
            raise serializers.ValidationError(_("The type of a phase cannot change."))
        return phase_type

    def validate(self, attrs):
        def value(field):
            return attrs.get(field, getattr(self.instance, field, None))

        plan = self.context["plan"]
        parent = value("parent")
        starts_on, ends_on = value("starts_on"), value("ends_on")
        self.validate_nesting(value("type"), parent)
        validate_period(
            starts_on,
            ends_on,
            container=parent or plan,
            contents=self.instance.children.all() if self.instance else None,
        )

        overlapping = PlanPhase.objects.filter(
            plan=plan, parent=parent, starts_on__lte=ends_on, ends_on__gte=starts_on
        )
        if self.instance is not None:
            overlapping = overlapping.exclude(pk=self.instance.pk)
        if (sibling := overlapping.first()) is not None:
            raise serializers.ValidationError(
                _("The phase overlaps %(name)s (%(starts_on)s to %(ends_on)s).")
                % {
                    "name": sibling.name,
                    "starts_on": sibling.starts_on.isoformat(),
                    "ends_on": sibling.ends_on.isoformat(),
                }
            )
        return attrs

    def validate_nesting(self, phase_type, parent):
        if PlanPhase.PARENT_TYPES[phase_type] == (parent.type if parent else None):
            return
        messages = {
            PlanPhase.Type.MACROCYCLE: _("A macrocycle cannot be inside another phase."),
            PlanPhase.Type.MESOCYCLE: _("A mesocycle must be inside a macrocycle."),
            PlanPhase.Type.MICROCYCLE: _("A microcycle must be inside a mesocycle."),
        }
        raise serializers.ValidationError({"parent": messages[phase_type]})


@extend_schema_field(PARAMETERS_SCHEMA)
class PrescriptionParametersField(serializers.DictField):
    """Values by parameter code. The exercise decides which ones are valid."""


class PrescribedExerciseSerializer(serializers.ModelSerializer):
    parameters = PrescriptionParametersField(
        help_text="Values of the parameters that the exercise supports, replaced as a "
        "whole. Quantities are returned in their canonical unit, and a bare number is "
        "read in that unit. The load is absolute (kg, g or lb) or relative to the "
        "athlete's maximum in the exercise (%)."
    )

    class Meta:
        model = PrescribedExercise
        fields = [
            "id",
            "session",
            "exercise",
            "block",
            "position",
            "parameters",
            "notes",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "session", "position", "created_at", "updated_at"]
        extra_kwargs = {
            "block": {
                "help_text": "Part of the session. Changing it moves the exercise to the "
                "end of the new block."
            },
            "position": {
                "help_text": "Place within the block, from 1. New exercises go last."
            },
        }

    def validate(self, attrs):
        # A new exercise may not support the parameters of the previous one.
        if "exercise" in attrs or "parameters" in attrs:
            exercise = attrs.get("exercise", getattr(self.instance, "exercise", None))
            values = attrs.get("parameters", getattr(self.instance, "parameters", None))
            try:
                attrs["parameters"] = clean_prescription(exercise, values)
            except serializers.ValidationError as error:
                raise serializers.ValidationError({"parameters": error.detail})
        return attrs


class PrescriptionIdsField(serializers.ListField):
    child = serializers.IntegerField()


class PrescriptionOrderSerializer(serializers.Serializer):
    """The whole arrangement of a session. Needs the session in the context."""

    warm_up = PrescriptionIdsField(help_text="Prescription ids of the warm-up, in order.")
    main = PrescriptionIdsField(help_text="Prescription ids of the main block, in order.")
    cool_down = PrescriptionIdsField(
        help_text="Prescription ids of the cool-down, in order."
    )

    def validate(self, attrs):
        given = sorted(pk for ids in attrs.values() for pk in ids)
        session = self.context["session"]
        if given != sorted(session.prescriptions.values_list("pk", flat=True)):
            raise serializers.ValidationError(
                _("Include every exercise of the session exactly once.")
            )
        return attrs


class PlannedSessionSerializer(serializers.ModelSerializer):
    """Needs the plan, locked when writing, in the context."""

    location = AthleteLocationField(queryset=Location.objects.none())
    prescriptions = PrescribedExerciseSerializer(
        many=True, read_only=True, help_text="Exercises in the order to perform them."
    )

    class Meta:
        model = PlannedSession
        fields = [
            "id",
            "plan",
            "date",
            "location",
            "name",
            "notes",
            "estimated_duration_s",
            "prescriptions",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "plan", "created_at", "updated_at"]
        extra_kwargs = {
            "date": {"help_text": "Civil date, within the dates of the plan."},
            "estimated_duration_s": {"help_text": "Estimated duration in seconds."},
        }

    def validate_date(self, date):
        plan = self.context["plan"]
        if not plan.starts_on <= date <= plan.ends_on:
            raise serializers.ValidationError(
                _("The session must be within the plan (%(starts_on)s to %(ends_on)s).")
                % {
                    "starts_on": plan.starts_on.isoformat(),
                    "ends_on": plan.ends_on.isoformat(),
                }
            )
        return date
