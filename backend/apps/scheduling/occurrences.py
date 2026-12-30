from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, time, timedelta
from enum import StrEnum
from zoneinfo import ZoneInfo

from django.db.models import Q

from apps.profile.services import athlete_time_zone
from apps.resources.models import Location

from .models import (
    OccasionalActivity,
    OccurrenceCompletion,
    RecurringActivity,
    TemporaryModification,
)

# An occurrence lasts up to 24 hours, so one that reaches the range, or overlaps
# another that does, starts at most two days away. Time zones shift dates by two more.
MARGIN = timedelta(days=4)


class StartTimeIssue(StrEnum):
    """Why a local start time does not name exactly one instant."""

    AMBIGUOUS = "ambiguous"
    NONEXISTENT = "nonexistent"


@dataclass(frozen=True)
class LocalOccurrence:
    """An activity on a date, both in the activity's own time zone."""

    activity: RecurringActivity | OccasionalActivity
    date: date
    start_time: time
    duration_s: int
    location: Location | None


@dataclass(frozen=True)
class Occurrence:
    """An activity at concrete instants, in the athlete's time zone."""

    local: LocalOccurrence
    starts_at: datetime
    ends_at: datetime
    start_time_issue: StartTimeIssue | None
    # May include occurrences outside the requested range.
    overlaps: tuple[LocalOccurrence, ...] = ()
    is_completed: bool = False


def expand_schedule(owner, first: date, last: date) -> list[Occurrence]:
    """Occurrences that take place, even in part, on the athlete's local dates.

    The range is inclusive. Intervals exclude their end, so consecutive activities do
    not overlap.
    """
    athlete_zone = athlete_time_zone(owner)
    range_start, range_end = day_bounds(first, last, athlete_zone)

    # Everything is compared in UTC: datetimes that share a time zone are compared by
    # their wall clock, which is wrong when it changes.
    occurrences = []
    for local in local_occurrences(owner, first - MARGIN, last + MARGIN):
        starts_at, issue = resolve_local_time(
            local.date, local.start_time, ZoneInfo(local.activity.time_zone)
        )
        ends_at = starts_at + timedelta(seconds=local.duration_s)
        occurrences.append(Occurrence(local, starts_at, ends_at, issue))
    occurrences.sort(key=lambda item: item.starts_at)
    completed = _completed_keys(owner, first - MARGIN, last + MARGIN)

    return [
        replace(
            item,
            starts_at=item.starts_at.astimezone(athlete_zone),
            ends_at=item.ends_at.astimezone(athlete_zone),
            overlaps=overlaps,
            is_completed=_completion_key(item.local) in completed,
        )
        for item, overlaps in zip(occurrences, _overlaps(occurrences), strict=True)
        if item.starts_at < range_end and item.ends_at > range_start
    ]


def _completion_key(local: LocalOccurrence) -> tuple[int | None, int | None, date | None]:
    """The columns that identify the occurrence in `OccurrenceCompletion`."""
    if isinstance(local.activity, OccasionalActivity):
        return None, local.activity.pk, None
    return local.activity.pk, None, local.date


def _completed_keys(owner, first: date, last: date):
    return set(
        OccurrenceCompletion.objects.filter(
            Q(recurring_date__range=(first, last))
            | Q(occasional_activity__date__range=(first, last)),
            owner=owner,
        ).values_list("recurring_activity_id", "occasional_activity_id", "recurring_date")
    )


def day_bounds(first: date, last: date, zone: ZoneInfo) -> tuple[datetime, datetime]:
    """UTC interval that covers an inclusive range of local dates."""
    start, _ = resolve_local_time(first, time(0), zone)
    end, _ = resolve_local_time(last + timedelta(days=1), time(0), zone)
    return start, end


def resolve_local_time(
    day: date, local_time: time, zone: ZoneInfo
) -> tuple[datetime, StartTimeIssue | None]:
    """UTC instant of a local time, and whether a clock change makes it doubtful.

    An ambiguous time takes its first instant. A nonexistent one moves forward by as
    much as the clock did.
    """
    wall_clock = datetime.combine(day, local_time)
    earlier, later = (
        wall_clock.replace(tzinfo=zone, fold=fold).astimezone(UTC) for fold in (0, 1)
    )
    if earlier == later:
        return earlier, None
    exists = earlier.astimezone(zone).replace(tzinfo=None, fold=0) == wall_clock
    return earlier, StartTimeIssue.AMBIGUOUS if exists else StartTimeIssue.NONEXISTENT


def _overlaps(occurrences: list[Occurrence]) -> list[tuple[LocalOccurrence, ...]]:
    """What each occurrence overlaps, given all of them sorted by start."""
    found: list[list[int]] = [[] for _ in occurrences]
    ongoing: list[int] = []
    for index, item in enumerate(occurrences):
        ongoing = [
            other for other in ongoing if occurrences[other].ends_at > item.starts_at
        ]
        for other in ongoing:
            found[index].append(other)
            found[other].append(index)
        ongoing.append(index)
    return [tuple(occurrences[other].local for other in others) for others in found]


def local_occurrences(owner, first: date, last: date) -> list[LocalOccurrence]:
    """Effective schedule in an inclusive range of local dates.

    Temporary modifications are applied while resolving, so once their range is over
    the rules produce their usual occurrences again.
    """
    occasional = OccasionalActivity.objects.filter(
        owner=owner, date__range=(first, last)
    ).select_related("location")
    rules = (
        RecurringActivity.objects.filter(owner=owner, starts_on__lte=last)
        .exclude(ends_on__lt=first)
        .select_related("location")
    )
    modifications = list(
        TemporaryModification.objects.filter(
            owner=owner, starts_on__lte=last, ends_on__gte=first
        )
        .select_related("location")
        .order_by("id")
    )

    occurrences = [_occurrence(activity, activity.date) for activity in occasional]
    for rule in rules:
        own = [
            modification
            for modification in modifications
            if modification.recurring_activity_id in (None, rule.pk)
        ]
        for day in rule.dates_between(first, last):
            occurrence = _modified_occurrence(rule, day, own)
            if occurrence is not None:
                occurrences.append(occurrence)
    return sorted(occurrences, key=lambda item: (item.date, item.start_time))


def _modified_occurrence(
    rule: RecurringActivity, day: date, modifications: list[TemporaryModification]
) -> LocalOccurrence | None:
    active = [item for item in modifications if item.starts_on <= day <= item.ends_on]
    if any(item.action == TemporaryModification.Action.CANCEL for item in active):
        return None
    # Oldest first, so the newest value of each field prevails.
    overrides = {
        field: value
        for item in active
        for field in TemporaryModification.OVERRIDE_FIELDS
        if (value := getattr(item, field)) is not None
    }
    return replace(_occurrence(rule, day), **overrides)


def _occurrence(
    activity: RecurringActivity | OccasionalActivity, day: date
) -> LocalOccurrence:
    return LocalOccurrence(
        activity=activity,
        date=day,
        start_time=activity.start_time,
        duration_s=activity.duration_s,
        location=activity.location,
    )
