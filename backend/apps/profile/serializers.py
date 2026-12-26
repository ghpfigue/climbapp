from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError as DjangoValidationError
from django.core.validators import MaxValueValidator
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from shared_kernel.measurements import FractionalCountError, Quantity

from apps.exercises.models import Exercise

from .capabilities import Status
from .models import (
    AthleteGoal,
    AthleteProfile,
    BodyMeasurement,
    CapabilityMeasurement,
    ExercisePreference,
    Injury,
)


class AthleteProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = AthleteProfile
        fields = [
            "display_name",
            "birth_date",
            "height_m",
            "weight_kg",
            "training_years",
            "weekly_training_sessions",
            "weekly_training_duration_s",
            "weekly_training_intensity",
        ]
        extra_kwargs = {
            "display_name": {"allow_blank": False},
            "height_m": {"help_text": "Height in meters."},
            "weight_kg": {"help_text": "Body mass in kilograms."},
            "training_years": {"help_text": "Years of sports training experience."},
            "weekly_training_sessions": {"help_text": "Training sessions per week."},
            "weekly_training_duration_s": {
                "help_text": "Total weekly training duration in seconds.",
            },
            "weekly_training_intensity": {
                "allow_blank": False,
                "help_text": "Typical self-reported training intensity for the week.",
            },
        }


class AthletePreferencesSerializer(serializers.ModelSerializer):
    class Meta:
        model = AthleteProfile
        fields = [
            "language",
            "time_zone",
            "unit_system",
            "boulder_grade_system",
            "sport_grade_system",
        ]


class ExercisePreferenceSerializer(serializers.ModelSerializer):
    exercise_id = serializers.PrimaryKeyRelatedField(
        source="exercise",
        queryset=Exercise.objects.all(),
        required=False,
        allow_null=True,
    )
    constraint_type = serializers.ChoiceField(
        choices=ExercisePreference.ConstraintType.choices,
        read_only=True,
    )

    class Meta:
        model = ExercisePreference
        fields = [
            "id",
            "exercise_id",
            "movement_pattern",
            "preference_type",
            "constraint_type",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "constraint_type", "created_at", "updated_at"]
        extra_kwargs = {
            "movement_pattern": {"required": False, "allow_null": True},
        }

    def validate(self, attrs):
        exercise = attrs.get(
            "exercise", self.instance.exercise if self.instance else None
        )
        movement_pattern = attrs.get(
            "movement_pattern", self.instance.movement_pattern if self.instance else None
        )
        if (exercise is None) == (movement_pattern is None):
            raise serializers.ValidationError(
                {
                    "non_field_errors": [
                        _("Select exactly one exercise or movement pattern.")
                    ]
                }
            )

        matches = ExercisePreference.objects.filter(owner=self.context["request"].user)
        if exercise is not None:
            matches = matches.filter(exercise=exercise)
        else:
            matches = matches.filter(movement_pattern=movement_pattern)
        if self.instance is not None:
            matches = matches.exclude(pk=self.instance.pk)
        if matches.exists():
            raise serializers.ValidationError(
                {"non_field_errors": [_("This exercise preference already exists.")]}
            )
        return attrs


class BodyMeasurementSerializer(serializers.ModelSerializer):
    class Meta:
        model = BodyMeasurement
        fields = ["id", "measured_on", "weight_kg", "provenance", "created_at"]
        read_only_fields = ["id", "created_at"]
        extra_kwargs = {
            "measured_on": {"help_text": "Civil date on which the weight was measured."},
            "weight_kg": {"help_text": "Body mass in kilograms."},
            "provenance": {"help_text": "How the body weight measurement was obtained."},
        }


class BodyMeasurementFiltersSerializer(serializers.Serializer):
    date_from = serializers.DateField(
        required=False, help_text="Include measurements on or after this date."
    )
    date_to = serializers.DateField(
        required=False, help_text="Include measurements on or before this date."
    )

    def validate(self, attrs):
        if (
            attrs.get("date_from")
            and attrs.get("date_to")
            and attrs["date_from"] > attrs["date_to"]
        ):
            raise serializers.ValidationError(
                {"date_to": "Must be on or after date_from."}
            )
        return attrs


class AthleteGoalSerializer(serializers.ModelSerializer):
    class Meta:
        model = AthleteGoal
        fields = [
            "id",
            "type",
            "description",
            "target_metric",
            "priority",
            "target_date",
            "status",
            "status_changed_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["status", "status_changed_at", "created_at", "updated_at"]
        extra_kwargs = {
            "type": {
                "allow_blank": False,
                "help_text": "Category chosen by the athlete.",
            },
            "description": {"allow_blank": False},
            "target_metric": {
                "help_text": "Optional observable success metric represented as JSON.",
            },
            "target_date": {"help_text": "Optional target date in YYYY-MM-DD format."},
        }


class AthleteGoalUpdateSerializer(AthleteGoalSerializer):
    status = serializers.ChoiceField(
        choices=AthleteGoal.Status.choices,
        required=False,
    )


class AthleteGoalFiltersSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=AthleteGoal.Status.choices,
        required=False,
    )


class AthleteGoalConflictSerializer(serializers.Serializer):
    detail = serializers.CharField()
    code = serializers.CharField()
    limit = serializers.IntegerField(min_value=1)


class InjuryFiltersSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Injury.Status.choices, required=False)


class InjurySerializer(serializers.ModelSerializer):
    class Meta:
        model = Injury
        fields = [
            "id",
            "description",
            "body_zone",
            "severity",
            "status",
            "restricted_movement_patterns",
            "created_at",
            "updated_at",
            "status_changed_at",
            "resolved_at",
        ]
        read_only_fields = [
            "id",
            "created_at",
            "updated_at",
            "status_changed_at",
            "resolved_at",
        ]

    def create(self, validated_data):
        now = timezone.now()
        validated_data["status_changed_at"] = now
        if validated_data.get("status", Injury.Status.ACTIVE) == Injury.Status.RESOLVED:
            validated_data["resolved_at"] = now
        return super().create(validated_data)

    def update(self, instance, validated_data):
        new_status = validated_data.get("status")
        if new_status is not None and new_status != instance.status:
            now = timezone.now()
            validated_data["status_changed_at"] = now
            validated_data["resolved_at"] = (
                now if new_status == Injury.Status.RESOLVED else None
            )
        return super().update(instance, validated_data)


class CapabilityMeasurementSerializer(serializers.ModelSerializer):
    class Meta:
        model = CapabilityMeasurement
        fields = [
            "id",
            "dimension",
            "metric",
            "value",
            "unit",
            "provenance",
            "date",
            "confidence",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]
        extra_kwargs = {
            "dimension": {"help_text": "Capability dimension from the catalog."},
            "metric": {
                "help_text": "Code of the metric or scale observed, e.g. max_hang_time."
            },
            "value": {
                "help_text": "Observed amount in the given unit. Returned in the canonical "
                "unit, as a decimal string."
            },
            "unit": {
                "help_text": "Unit of the sent value. Pounds and minutes are converted to "
                "kilograms and seconds for storage."
            },
            "date": {
                "help_text": "Civil date of the observation. It cannot be in the future."
            },
            "provenance": {
                "help_text": "Origin of the value: measured, self_reported, estimated, "
                "imported, calculated, ai_inferred or unknown."
            },
            "confidence": {
                "help_text": "How trustworthy the value is: high, medium or low."
            },
        }

    def validate(self, attrs):
        try:
            quantity = Quantity.from_value(
                attrs["value"],
                attrs["unit"],
                decimal_places=CapabilityMeasurement.VALUE_DECIMAL_PLACES,
            )
        except FractionalCountError:
            raise serializers.ValidationError(
                {"value": _("Enter a whole number of repetitions.")}
            ) from None
        try:
            MaxValueValidator(CapabilityMeasurement.storage_limit())(quantity.value)
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"value": exc.messages}) from None
        return attrs | {"value": quantity.value, "unit": quantity.unit.value}


class CapabilityStateSerializer(serializers.Serializer):
    dimension = serializers.ChoiceField(choices=CapabilityMeasurement.Dimension.choices)
    status = serializers.ChoiceField(
        choices=Status.choices,
        help_text="unknown when the athlete has no record for the dimension.",
    )
    current = CapabilityMeasurementSerializer(
        allow_null=True, help_text="Record in force, or null when the status is unknown."
    )


class CapabilityMeasurementFiltersSerializer(serializers.Serializer):
    dimension = serializers.ChoiceField(
        choices=CapabilityMeasurement.Dimension.choices, required=False
    )
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)
