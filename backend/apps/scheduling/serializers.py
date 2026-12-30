from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from apps.resources.models import Location
from apps.resources.serializers import AthleteLocationField

from .models import RecurringActivity


class RecurringActivitySerializer(serializers.ModelSerializer):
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
            "time_zone": {
                "help_text": "IANA time zone of the rule. Defaults to the athlete's time zone."
            },
            "duration_s": {"help_text": "Duration in seconds, up to 24 hours."},
            "is_locked": {
                "help_text": "Locked activities cannot be removed, replaced or rescheduled by the planner."
            },
        }

    def validate_weekdays(self, weekdays):
        return sorted(set(weekdays))

    def validate(self, attrs):
        # An omitted starts_on takes the model default, so resolve it before comparing.
        if self.instance is None:
            attrs.setdefault(
                "starts_on", RecurringActivity._meta.get_field("starts_on").get_default()
            )
        starts_on = attrs.get("starts_on", getattr(self.instance, "starts_on", None))
        ends_on = attrs.get("ends_on", getattr(self.instance, "ends_on", None))
        if ends_on is not None and ends_on < starts_on:
            raise serializers.ValidationError(
                {"ends_on": _("The end date cannot be before the start date.")}
            )
        return attrs
