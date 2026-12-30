from collections.abc import Iterator
from datetime import date, timedelta

from django.contrib.postgres.fields import ArrayField
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from apps.identity.models import OwnedModel
from apps.resources.models import Location
from shared_kernel.time_zones import validate_iana_time_zone


MAX_DURATION_S = 24 * 60 * 60


class ScheduledActivity(OwnedModel):
    """What every activity of the schedule has, whether it repeats or not."""

    class Type(models.TextChoices):
        CLIMBING = "climbing", "Climbing"
        STRENGTH = "strength", "Strength"
        CARDIO = "cardio", "Cardio"
        OTHER_SPORT = "other_sport", "Other sport"
        REST = "rest", "Rest"

    class Flexibility(models.TextChoices):
        FIXED = "fixed", "Fixed"
        FLEXIBLE = "flexible", "Flexible"

    type = models.CharField(max_length=16, choices=Type.choices)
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
        related_name="+",
    )
    flexibility = models.CharField(max_length=8, choices=Flexibility.choices)
    is_locked = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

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


class RecurringActivity(ScheduledActivity):
    """A weekly rule in local time; it does not store concrete occurrences."""

    class Weekday(models.IntegerChoices):
        """ISO 8601 weekdays, comparable with `date.isoweekday()`."""

        MONDAY = 1, "Monday"
        TUESDAY = 2, "Tuesday"
        WEDNESDAY = 3, "Wednesday"
        THURSDAY = 4, "Thursday"
        FRIDAY = 5, "Friday"
        SATURDAY = 6, "Saturday"
        SUNDAY = 7, "Sunday"

    weekdays = ArrayField(models.PositiveSmallIntegerField(choices=Weekday.choices))
    starts_on = models.DateField(default=timezone.localdate)
    ends_on = models.DateField(null=True, blank=True)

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

    def dates_between(self, first: date, last: date) -> Iterator[date]:
        """Local dates of the rule in an inclusive range, before any modification."""
        first = max(first, self.starts_on)
        if self.ends_on is not None:
            last = min(last, self.ends_on)
        for offset in range((last - first).days + 1):
            day = first + timedelta(days=offset)
            if day.isoweekday() in self.weekdays:
                yield day


class OccasionalActivity(ScheduledActivity):
    """An activity that happens once, on a local date."""

    date = models.DateField()

    class Meta:
        ordering = ["date", "start_time", "id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(duration_s__range=(1, MAX_DURATION_S)),
                name="occasional_activity_duration_range",
            ),
        ]


class TemporaryModification(OwnedModel):
    """Alters recurring occurrences in an inclusive date range, never the rules."""

    class Action(models.TextChoices):
        CANCEL = "cancel", "Cancel"
        CHANGE = "change", "Change"

    # Values that replace those of the rule; null keeps the usual one.
    OVERRIDE_FIELDS = ("start_time", "duration_s", "location")

    recurring_activity = models.ForeignKey(
        RecurringActivity,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="temporary_modifications",
    )
    action = models.CharField(max_length=8, choices=Action.choices)
    starts_on = models.DateField()
    ends_on = models.DateField()
    start_time = models.TimeField(null=True, blank=True)
    duration_s = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(MAX_DURATION_S)],
    )
    location = models.ForeignKey(
        Location,
        null=True,
        blank=True,
        on_delete=models.RESTRICT,
        related_name="+",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["starts_on", "id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(ends_on__gte=models.F("starts_on")),
                name="temporary_modification_date_range",
            ),
            models.CheckConstraint(
                condition=models.Q(duration_s__isnull=True)
                | models.Q(duration_s__range=(1, MAX_DURATION_S)),
                name="temporary_modification_duration_range",
            ),
            models.CheckConstraint(
                condition=models.Q(
                    action="cancel",
                    start_time__isnull=True,
                    duration_s__isnull=True,
                    location__isnull=True,
                )
                | (
                    models.Q(action="change", recurring_activity__isnull=False)
                    & (
                        models.Q(start_time__isnull=False)
                        | models.Q(duration_s__isnull=False)
                        | models.Q(location__isnull=False)
                    )
                ),
                name="temporary_modification_matches_action",
            ),
        ]


class OccurrenceCompletion(OwnedModel):
    """Marks an occurrence as done. Whoever records what was done refers to it.

    Occurrences are not stored, so a recurring one is identified by its rule and local
    date. An occasional activity happens once, so it stays done if its date is edited.
    """

    recurring_activity = models.ForeignKey(
        RecurringActivity,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="completions",
    )
    occasional_activity = models.OneToOneField(
        OccasionalActivity,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="completion",
    )
    recurring_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=models.Q(
                    recurring_activity__isnull=False,
                    recurring_date__isnull=False,
                    occasional_activity__isnull=True,
                )
                | models.Q(
                    recurring_activity__isnull=True,
                    recurring_date__isnull=True,
                    occasional_activity__isnull=False,
                ),
                name="occurrence_completion_single_activity",
            ),
            models.UniqueConstraint(
                fields=["recurring_activity", "recurring_date"],
                name="occurrence_completion_unique_recurring",
            ),
        ]

    @property
    def date(self) -> date:
        """Local date of the occurrence in the time zone of its activity."""
        if self.occasional_activity is not None:
            return self.occasional_activity.date
        assert self.recurring_date is not None
        return self.recurring_date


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
