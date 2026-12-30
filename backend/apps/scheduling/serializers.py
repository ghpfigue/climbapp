from datetime import date

from django.core.validators import MaxValueValidator, MinValueValidator
from django.utils.translation import gettext_lazy as _
from drf_spectacular.utils import PolymorphicProxySerializer, extend_schema_field
from rest_framework import serializers

from apps.resources.models import Location
from apps.resources.serializers import AthleteLocationField

from .constraints import PARAMETER_SERIALIZERS, validate_constraint_parameters
from .models import (
    OccasionalActivity,
    RecurringActivity,
    ScheduleConstraint,
    TemporaryModification,
)
from .occurrences import StartTimeIssue


MAX_RANGE_DAYS = 92
TIME_ZONE_HELP = "IANA time zone of the activity. Defaults to the athlete's time zone."
DURATION_HELP = "Duration in seconds, up to 24 hours."
LOCKED_HELP = (
    "Locked activities cannot be removed, replaced or rescheduled by the planner."
)
END_BEFORE_START = _("The end date cannot be before the start date.")


class ScheduledActivitySerializer(serializers.ModelSerializer):
    # Explicit formats reject UTC offsets, which the default parser silently drops.
    start_time = serializers.TimeField(
        input_formats=["%H:%M", "%H:%M:%S"],
        help_text="Local start time in time_zone, as HH:MM or HH:MM:SS without offset.",
    )
    location = AthleteLocationField(
        queryset=Location.objects.none(), required=False, allow_null=True
    )
    is_removable = serializers.BooleanField(
        read_only=True,
        help_text="Whether the planner may remove the activity. False when locked.",
    )
    is_replaceable = serializers.BooleanField(
        read_only=True,
        help_text="Whether the planner may replace the activity. False when locked.",
    )
    is_reschedulable = serializers.BooleanField(
        read_only=True,
        help_text="Whether the planner may propose another time. False when locked or fixed.",
    )


class RecurringActivitySerializer(ScheduledActivitySerializer):
    class Meta:
        model = RecurringActivity
        fields = [
            "id",
            "owner",
            "type",
            "weekdays",
            "starts_on",
            "ends_on",
            "start_time",
            "time_zone",
            "duration_s",
            "location",
            "flexibility",
            "is_locked",
            "is_removable",
            "is_replaceable",
            "is_reschedulable",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "owner", "created_at", "updated_at"]
        extra_kwargs = {
            "weekdays": {
                "allow_empty": False,
                "help_text": "ISO weekdays on which it repeats every week, from 1 (Monday) to 7 (Sunday).",
            },
            "starts_on": {
                "help_text": "First local date the rule applies to. Defaults to today."
            },
            "ends_on": {
                "help_text": "Last local date the rule applies to, inclusive. Null means no end."
            },
            "time_zone": {"help_text": TIME_ZONE_HELP},
            "duration_s": {"help_text": DURATION_HELP},
            "is_locked": {"help_text": LOCKED_HELP},
        }

    def validate_weekdays(self, weekdays):
        return sorted(set(weekdays))

    def validate(self, attrs):
        # An omitted starts_on takes the model default, so resolve it before comparing.
        if self.instance is None:
            attrs.setdefault(
                "starts_on",
                RecurringActivity._meta.get_field("starts_on").get_default(),
            )
        starts_on = attrs.get("starts_on", getattr(self.instance, "starts_on", None))
        ends_on = attrs.get("ends_on", getattr(self.instance, "ends_on", None))
        if ends_on is not None and ends_on < starts_on:
            raise serializers.ValidationError({"ends_on": END_BEFORE_START})
        return attrs


class OccasionalActivitySerializer(ScheduledActivitySerializer):
    class Meta:
        model = OccasionalActivity
        fields = [
            "id",
            "owner",
            "type",
            "date",
            "start_time",
            "time_zone",
            "duration_s",
            "location",
            "flexibility",
            "is_locked",
            "is_removable",
            "is_replaceable",
            "is_reschedulable",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "owner", "created_at", "updated_at"]
        extra_kwargs = {
            "date": {"help_text": "The only local date on which it happens."},
            "time_zone": {"help_text": TIME_ZONE_HELP},
            "duration_s": {"help_text": DURATION_HELP},
            "is_locked": {"help_text": LOCKED_HELP},
        }


class AthleteRecurringActivityField(serializers.PrimaryKeyRelatedField):
    """Accept only the authenticated athlete's recurring activities."""

    def get_queryset(self):
        request = self.context.get("request")
        if request is None or not request.user.is_authenticated:
            return RecurringActivity.objects.none()
        return RecurringActivity.objects.filter(owner=request.user)


class TemporaryModificationSerializer(serializers.ModelSerializer):
    recurring_activity = AthleteRecurringActivityField(
        queryset=RecurringActivity.objects.none(),
        required=False,
        allow_null=True,
        help_text=(
            "Activity it alters. Null cancels every recurring activity in the range; "
            "occasional activities are kept."
        ),
    )
    start_time = serializers.TimeField(
        input_formats=["%H:%M", "%H:%M:%S"],
        required=False,
        allow_null=True,
        help_text=(
            "Temporary start time in the time zone of the activity, without offset. "
            "Null keeps the usual one."
        ),
    )
    location = AthleteLocationField(
        queryset=Location.objects.none(),
        required=False,
        allow_null=True,
        help_text="Temporary location. Null keeps the usual one.",
    )

    class Meta:
        model = TemporaryModification
        fields = [
            "id",
            "owner",
            "recurring_activity",
            "action",
            "starts_on",
            "ends_on",
            "start_time",
            "duration_s",
            "location",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "owner", "created_at", "updated_at"]
        extra_kwargs = {
            "action": {
                "help_text": (
                    "Cancel the occurrences or change some of their values. If several "
                    "modifications reach the same occurrence, a cancellation wins; "
                    "otherwise the newest value of each field applies."
                )
            },
            "starts_on": {"help_text": "First local date affected."},
            "ends_on": {
                "help_text": "Last local date affected, inclusive. Equal to starts_on for a single date."
            },
            "duration_s": {
                "help_text": "Temporary duration in seconds. Null keeps the usual one."
            },
        }

    def validate(self, attrs):
        def value(field):
            return attrs.get(field, getattr(self.instance, field, None))

        if value("ends_on") < value("starts_on"):
            raise serializers.ValidationError({"ends_on": END_BEFORE_START})

        activity = value("recurring_activity")
        overrides = [
            field
            for field in TemporaryModification.OVERRIDE_FIELDS
            if value(field) is not None
        ]
        if value("action") == TemporaryModification.Action.CANCEL:
            if overrides:
                message = _("A cancellation cannot change the activity.")
                raise serializers.ValidationError(dict.fromkeys(overrides, message))
        elif activity is None:
            raise serializers.ValidationError(
                {"recurring_activity": _("Select the activity to change.")}
            )
        elif not overrides:
            raise serializers.ValidationError(
                _("Enter a temporary start time, duration or location.")
            )

        # Otherwise a mistaken date would be saved without any effect.
        if activity is not None and not any(
            activity.dates_between(value("starts_on"), value("ends_on"))
        ):
            raise serializers.ValidationError(
                {"starts_on": _("The activity does not take place on those dates.")}
            )
        return attrs


@extend_schema_field(
    PolymorphicProxySerializer(
        component_name="ScheduleConstraintParameters",
        serializers=list(PARAMETER_SERIALIZERS.values()),
        resource_type_field_name=None,
    )
)
class ConstraintParametersField(serializers.JSONField):
    """Parameters whose schema depends on the constraint type."""


class ScheduleConstraintSerializer(serializers.ModelSerializer):
    parameters = ConstraintParametersField(
        help_text="Parameters of the constraint type. An update replaces all of them."
    )

    class Meta:
        model = ScheduleConstraint
        fields = [
            "id",
            "owner",
            "type",
            "severity",
            "parameters",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "owner", "created_at", "updated_at"]
        extra_kwargs = {
            "type": {
                "help_text": "rest_days: days without training. max_duration: maximum "
                "training time, once per severity. time_window: when to train."
            },
            "severity": {
                "help_text": "hard: the planner must comply. soft: a preference that can yield."
            },
        }

    def validate(self, attrs):
        # A partial update can change the type alone, so check the resulting whole.
        constraint_type = attrs.get("type", getattr(self.instance, "type", None))
        severity = attrs.get("severity", getattr(self.instance, "severity", None))
        parameters = attrs.get("parameters", getattr(self.instance, "parameters", None))
        try:
            attrs["parameters"] = validate_constraint_parameters(
                constraint_type, parameters
            )
        except serializers.ValidationError as exc:
            raise serializers.ValidationError({"parameters": exc.detail}) from None
        if constraint_type == ScheduleConstraint.Type.MAX_DURATION:
            self.validate_single_max_duration(severity)
        return attrs

    def validate_single_max_duration(self, severity):
        duplicates = ScheduleConstraint.objects.filter(
            owner=self.context["request"].user,
            type=ScheduleConstraint.Type.MAX_DURATION,
            severity=severity,
        )
        if self.instance is not None:
            duplicates = duplicates.exclude(pk=self.instance.pk)
        if duplicates.exists():
            raise serializers.ValidationError(
                {
                    "type": _(
                        "You already have a maximum duration with this severity. Edit it instead."
                    )
                }
            )


class CalendarDateField(serializers.DateField):
    """A date far enough from the limits of the calendar to operate with it."""

    def __init__(self, **kwargs):
        super().__init__(
            validators=[
                MinValueValidator(date(1900, 1, 1)),
                MaxValueValidator(date(2200, 12, 31)),
            ],
            **kwargs,
        )


class OccurrenceFiltersSerializer(serializers.Serializer):
    starts_on = CalendarDateField(help_text="First date, in the athlete's time zone.")
    ends_on = CalendarDateField(
        help_text=f"Last date, inclusive. The range covers up to {MAX_RANGE_DAYS} days."
    )

    def validate(self, attrs):
        days = (attrs["ends_on"] - attrs["starts_on"]).days + 1
        if days < 1:
            raise serializers.ValidationError({"ends_on": END_BEFORE_START})
        if days > MAX_RANGE_DAYS:
            raise serializers.ValidationError(
                {
                    "ends_on": _("The range cannot exceed %(days)d days.")
                    % {"days": MAX_RANGE_DAYS}
                }
            )
        return attrs


class OccurrenceReferenceSerializer(serializers.Serializer):
    """Identifies an occurrence. It has no id because it is not stored."""

    recurring_activity = serializers.SerializerMethodField(
        help_text="Recurring activity it comes from. Null if it is occasional."
    )
    occasional_activity = serializers.SerializerMethodField(
        help_text="Occasional activity it comes from. Null if it is recurring."
    )
    date = serializers.DateField(
        help_text="Local date in the time zone of the activity, as used by temporary "
        "modifications. It can differ from the date of starts_at."
    )

    def get_recurring_activity(self, occurrence) -> int | None:
        return self.activity_id(occurrence, RecurringActivity)

    def get_occasional_activity(self, occurrence) -> int | None:
        return self.activity_id(occurrence, OccasionalActivity)

    def activity_id(self, occurrence, model):
        activity = occurrence.activity
        return activity.pk if isinstance(activity, model) else None


class AthleteOccasionalActivityField(serializers.PrimaryKeyRelatedField):
    """Accept only the authenticated athlete's occasional activities."""

    def get_queryset(self):
        request = self.context.get("request")
        if request is None or not request.user.is_authenticated:
            return OccasionalActivity.objects.none()
        return OccasionalActivity.objects.filter(owner=request.user)


class CompletedOccurrenceSerializer(serializers.Serializer):
    """Reference to the occurrence that a record completes.

    `completions.resolve_completion` turns the validated reference into a completion.
    """

    recurring_activity = AthleteRecurringActivityField(
        queryset=RecurringActivity.objects.none(),
        required=False,
        allow_null=True,
        default=None,
        help_text="Recurring activity it comes from. Null if it is occasional.",
    )
    occasional_activity = AthleteOccasionalActivityField(
        queryset=OccasionalActivity.objects.none(),
        required=False,
        allow_null=True,
        default=None,
        help_text="Occasional activity it comes from. Null if it is recurring.",
    )
    date = CalendarDateField(
        help_text="Local date in the time zone of the scheduled activity, as listed "
        "in the schedule occurrences."
    )

    def validate(self, attrs):
        if (attrs["recurring_activity"] is None) == (
            attrs["occasional_activity"] is None
        ):
            raise serializers.ValidationError(
                _("Select either a recurring or an occasional activity.")
            )
        return attrs


class OccurrenceSerializer(serializers.Serializer):
    occurrence = OccurrenceReferenceSerializer(source="local")
    type = serializers.ChoiceField(
        source="local.activity.type", choices=RecurringActivity.Type.choices
    )
    starts_at = serializers.DateTimeField(
        help_text="Start in the athlete's time zone, with its UTC offset."
    )
    ends_at = serializers.DateTimeField(
        help_text="End in the athlete's time zone, exclusive."
    )
    duration_s = serializers.IntegerField(source="local.duration_s")
    location: serializers.PrimaryKeyRelatedField[Location] = (
        serializers.PrimaryKeyRelatedField(
            source="local.location", read_only=True, allow_null=True
        )
    )
    flexibility = serializers.ChoiceField(
        source="local.activity.flexibility",
        choices=RecurringActivity.Flexibility.choices,
    )
    is_locked = serializers.BooleanField(source="local.activity.is_locked")
    is_removable = serializers.BooleanField(source="local.activity.is_removable")
    is_replaceable = serializers.BooleanField(source="local.activity.is_replaceable")
    is_reschedulable = serializers.BooleanField(
        source="local.activity.is_reschedulable"
    )
    is_completed = serializers.BooleanField(
        help_text="Whether the athlete recorded it as done."
    )
    start_time_issue = serializers.ChoiceField(
        choices=[(issue.value, issue.value) for issue in StartTimeIssue],
        allow_null=True,
        help_text="Set when a clock change makes the local start time doubtful. "
        "ambiguous: it happens twice and the first one is used. nonexistent: it is "
        "skipped, so it moves forward as much as the clock. Otherwise null.",
    )
    overlaps = OccurrenceReferenceSerializer(
        many=True,
        help_text="Occurrences at the same time, even if they are outside the range. "
        "Consecutive ones do not overlap.",
    )


class FreeTimeFiltersSerializer(serializers.Serializer):
    date = CalendarDateField(help_text="Date in the athlete's time zone.")


class FreeSlotSerializer(serializers.Serializer):
    starts_at = serializers.DateTimeField()
    ends_at = serializers.DateTimeField(help_text="Exclusive.")


class FreeTimeSerializer(serializers.Serializer):
    date = serializers.DateField()
    slots = FreeSlotSerializer(
        many=True,
        help_text="Time without activities that the hard constraints allow, in the "
        "athlete's time zone. Empty on rest days or without training time left.",
    )
    remaining_training_s = serializers.IntegerField(
        allow_null=True,
        help_text="Training time left under the hard daily and weekly maximums, in "
        "seconds. The slots can add up to more. Null means no maximum.",
    )
