from collections.abc import Iterable
from dataclasses import dataclass
from datetime import UTC, date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from apps.profile.services import athlete_time_zone

from .models import ScheduleConstraint, ScheduledActivity
from .occurrences import Occurrence, day_bounds, expand_schedule, resolve_local_time


# [start, end) in UTC, because wall clocks are not comparable when they change.
type Interval = tuple[datetime, datetime]


@dataclass(frozen=True)
class FreeSlot:
    starts_at: datetime
    ends_at: datetime


@dataclass(frozen=True)
class FreeTime:
    """When the athlete can still train on a local date, in their time zone."""

    date: date
    slots: tuple[FreeSlot, ...]
    # Training time left under the hard maximums, whatever the slots add up to.
    # None means that there is no maximum.
    remaining_training_s: int | None


def free_time(owner, day: date) -> FreeTime:
    """Time without activities that the hard constraints allow for training."""
    zone = athlete_time_zone(owner)
    monday = day - timedelta(days=day.isoweekday() - 1)
    week = expand_schedule(owner, monday, monday + timedelta(days=6))
    constraints: dict[str, list[dict]] = {kind: [] for kind in ScheduleConstraint.Type}
    for constraint in ScheduleConstraint.objects.filter(
        owner=owner, severity=ScheduleConstraint.Severity.HARD
    ):
        constraints[constraint.type].append(constraint.parameters)

    remaining = _remaining_training(
        week, constraints[ScheduleConstraint.Type.MAX_DURATION], day, monday, zone
    )
    is_rest_day = any(
        day.isoweekday() in parameters["weekdays"]
        for parameters in constraints[ScheduleConstraint.Type.REST_DAYS]
    )
    free: list[Interval] = []
    if not is_rest_day and remaining != 0:
        free = _subtract(
            _allowed_hours(constraints[ScheduleConstraint.Type.TIME_WINDOW], day, zone),
            _merge(_interval(item) for item in week),
        )
    return FreeTime(
        date=day,
        slots=tuple(
            FreeSlot(start.astimezone(zone), end.astimezone(zone))
            for start, end in free
        ),
        remaining_training_s=remaining,
    )


def _allowed_hours(windows: list[dict], day: date, zone: ZoneInfo) -> list[Interval]:
    """The windows of the day are alternatives. Without any, the whole day is allowed."""
    windows = [window for window in windows if day.isoweekday() in window["weekdays"]]
    if not windows:
        return [day_bounds(day, day, zone)]
    allowed = []
    for window in windows:
        start_time = time.fromisoformat(window["start_time"])
        end_time = time.fromisoformat(window["end_time"])
        # 00:00 is the end of the day.
        end_day = day if end_time != time(0) else day + timedelta(days=1)
        start, _ = resolve_local_time(day, start_time, zone)
        end, _ = resolve_local_time(end_day, end_time, zone)
        allowed.append((start, end))
    return _merge(allowed)


def _remaining_training(
    week: list[Occurrence],
    maximums: list[dict],
    day: date,
    monday: date,
    zone: ZoneInfo,
) -> int | None:
    training = _merge(
        _interval(item)
        for item in week
        if item.local.activity.type != ScheduledActivity.Type.REST
    )
    periods = {
        "max_daily_s": day_bounds(day, day, zone),
        "max_weekly_s": day_bounds(monday, monday + timedelta(days=6), zone),
    }
    return min(
        (
            max(0, maximum[name] - _seconds_within(training, period))
            for maximum in maximums
            for name, period in periods.items()
            if name in maximum
        ),
        default=None,
    )


def _interval(occurrence: Occurrence) -> Interval:
    return occurrence.starts_at.astimezone(UTC), occurrence.ends_at.astimezone(UTC)


def _merge(intervals: Iterable[Interval]) -> list[Interval]:
    """Sorted union, without empty intervals."""
    merged: list[Interval] = []
    for start, end in sorted(intervals):
        if start >= end:
            continue
        if merged and start <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], end))
        else:
            merged.append((start, end))
    return merged


def _subtract(intervals: list[Interval], busy: list[Interval]) -> list[Interval]:
    """What is left of the intervals. Both lists must be merged."""
    free = []
    for start, end in intervals:
        for busy_start, busy_end in busy:
            if busy_end <= start or busy_start >= end:
                continue
            if busy_start > start:
                free.append((start, busy_start))
            start = busy_end
            if start >= end:
                break
        if start < end:
            free.append((start, end))
    return free


def _seconds_within(intervals: list[Interval], period: Interval) -> int:
    clipped = (min(end, period[1]) - max(start, period[0]) for start, end in intervals)
    return sum(max(0, int(length.total_seconds())) for length in clipped)
