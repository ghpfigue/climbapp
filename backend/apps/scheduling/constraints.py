"""Parameter schemas of each schedule constraint type.

Parameters are stored exactly as these serializers represent them: defaults
filled in, weekdays sorted and times as HH:MM:SS.
"""

from datetime import time
from typing import Any

from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from .models import RecurringActivity, ScheduleConstraint


DAY_S = 24 * 60 * 60
WEEK_S = 7 * DAY_S
ALL_WEEKDAYS = [int(day) for day in RecurringActivity.Weekday.values]


class WeekdaysField(serializers.ListField):
    child = serializers.ChoiceField(choices=RecurringActivity.Weekday.choices)

    def __init__(self, **kwargs):
        super().__init__(allow_empty=False, **kwargs)

    def to_internal_value(self, data):
        return sorted(set(super().to_internal_value(data)))


class ConstraintParametersSerializer(serializers.Serializer):
    # Unknown parameters would otherwise be silently ignored.
    def to_internal_value(self, data):
        if isinstance(data, dict) and (unknown := data.keys() - self.fields.keys()):
            raise serializers.ValidationError(
                {
                    name: [_("This constraint type does not support this parameter.")]
                    for name in sorted(unknown)
                }
            )
        return super().to_internal_value(data)


class RestDaysParametersSerializer(ConstraintParametersSerializer):
    weekdays = WeekdaysField(
        help_text="ISO weekdays without training, from 1 (Monday) to 7 (Sunday)."
    )


class MaxDurationParametersSerializer(ConstraintParametersSerializer):
    max_daily_s = serializers.IntegerField(
        min_value=1,
        max_value=DAY_S,
        required=False,
        help_text="Maximum training time per local day, in seconds.",
    )
    max_weekly_s = serializers.IntegerField(
        min_value=1,
        max_value=WEEK_S,
        required=False,
        help_text="Maximum training time per week from Monday to Sunday, in seconds.",
    )

    def validate(self, attrs):
        if not attrs:
            raise serializers.ValidationError(
                _("Enter a daily maximum, a weekly maximum or both.")
            )
        daily, weekly = attrs.get("max_daily_s"), attrs.get("max_weekly_s")
        if daily is not None and weekly is not None and daily > weekly:
            raise serializers.ValidationError(
                {
                    "max_daily_s": _(
                        "The daily maximum cannot be greater than the weekly maximum."
                    )
                }
            )
        return attrs


class TimeWindowParametersSerializer(ConstraintParametersSerializer):
    weekdays = WeekdaysField(
        default=lambda: list(ALL_WEEKDAYS),
        help_text="ISO weekdays the window applies to. Defaults to every day.",
    )
    # Explicit formats reject UTC offsets, which the default parser silently drops.
    start_time = serializers.TimeField(
        input_formats=["%H:%M", "%H:%M:%S"],
        help_text="Local start of the window, inclusive.",
    )
    end_time = serializers.TimeField(
        input_formats=["%H:%M", "%H:%M:%S"],
        help_text="Local end of the window, exclusive. 00:00 means the end of the day.",
    )

    def validate(self, attrs):
        end_time = attrs["end_time"]
        if end_time != time(0) and end_time <= attrs["start_time"]:
            raise serializers.ValidationError(
                {"end_time": _("The end time must be after the start time.")}
            )
        return attrs


PARAMETER_SERIALIZERS: dict[str, type[ConstraintParametersSerializer]] = {
    ScheduleConstraint.Type.REST_DAYS: RestDaysParametersSerializer,
    ScheduleConstraint.Type.MAX_DURATION: MaxDurationParametersSerializer,
    ScheduleConstraint.Type.TIME_WINDOW: TimeWindowParametersSerializer,
}


def validate_constraint_parameters(constraint_type: str, parameters: Any) -> dict:
    """Return the normalized parameters, or raise a DRF ValidationError per parameter."""
    serializer = PARAMETER_SERIALIZERS[constraint_type](data=parameters)
    serializer.is_valid(raise_exception=True)
    return dict(serializer.data)
