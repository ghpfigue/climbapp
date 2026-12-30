from django.contrib.postgres.fields import ArrayField
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from apps.identity.models import OwnedModel
from apps.resources.models import Location
from shared_kernel.time_zones import validate_iana_time_zone


MAX_DURATION_S = 24 * 60 * 60


class RecurringActivity(OwnedModel):
    """A weekly rule in local time; it does not store concrete occurrences."""

    class Type(models.TextChoices):
        CLIMBING = "climbing", "Climbing"
        STRENGTH = "strength", "Strength"
        CARDIO = "cardio", "Cardio"
        OTHER_SPORT = "other_sport", "Other sport"
        REST = "rest", "Rest"

    class Weekday(models.IntegerChoices):
        """ISO 8601 weekdays, comparable with `date.isoweekday()`."""

        MONDAY = 1, "Monday"
        TUESDAY = 2, "Tuesday"
        WEDNESDAY = 3, "Wednesday"
        THURSDAY = 4, "Thursday"
        FRIDAY = 5, "Friday"
        SATURDAY = 6, "Saturday"
        SUNDAY = 7, "Sunday"

    class Flexibility(models.TextChoices):
        FIXED = "fixed", "Fixed"
        FLEXIBLE = "flexible", "Flexible"

    type = models.CharField(max_length=16, choices=Type.choices)
    weekdays = ArrayField(models.PositiveSmallIntegerField(choices=Weekday.choices))
    starts_on = models.DateField(default=timezone.localdate)
    ends_on = models.DateField(null=True, blank=True)
    start_time = models.TimeField()
    time_zone = models.CharField(
        max_length=64,
        default=timezone.get_current_timezone_name,
        validators=[validate_iana_time_zone],
    )
    duration_s = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(MAX_DURATION_S)]
    )
    location = models.ForeignKey(
        Location,
        null=True,
        blank=True,
        on_delete=models.RESTRICT,
        related_name="recurring_activities",
    )
    flexibility = models.CharField(max_length=8, choices=Flexibility.choices)
    is_locked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["start_time", "id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(duration_s__range=(1, MAX_DURATION_S)),
                name="recurring_activity_duration_range",
            ),
            models.CheckConstraint(
                condition=models.Q(weekdays__len__gt=0),
                name="recurring_activity_has_weekdays",
            ),
            models.CheckConstraint(
                condition=models.Q(ends_on__isnull=True)
                | models.Q(ends_on__gte=models.F("starts_on")),
                name="recurring_activity_date_range",
            ),
        ]

    # What the planner may do. The athlete can always edit their own schedule.

    @property
    def is_removable(self) -> bool:
        return not self.is_locked

    @property
    def is_replaceable(self) -> bool:
        return not self.is_locked

    @property
    def is_reschedulable(self) -> bool:
        return not self.is_locked and self.flexibility == self.Flexibility.FLEXIBLE


class ScheduleConstraint(OwnedModel):
    """A limit (hard) or preference (soft) that the planner reads.

    `constraints.py` defines the parameters of each type. Weekdays and times are
    local to the athlete's profile time zone.
    """

    class Type(models.TextChoices):
        REST_DAYS = "rest_days", "Rest days"
        MAX_DURATION = "max_duration", "Maximum duration"
        TIME_WINDOW = "time_window", "Time window"

    class Severity(models.TextChoices):
        HARD = "hard", "Hard"
        SOFT = "soft", "Soft"

    type = models.CharField(max_length=16, choices=Type.choices)
    severity = models.CharField(max_length=4, choices=Severity.choices)
    parameters = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["id"]
        constraints = [
            # Split across rows, a daily maximum could exceed the weekly one.
            models.UniqueConstraint(
                fields=["owner", "severity"],
                condition=models.Q(type="max_duration"),
                name="schedule_constraint_unique_max_duration",
            ),
        ]
