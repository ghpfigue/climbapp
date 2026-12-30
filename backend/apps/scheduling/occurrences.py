from dataclasses import dataclass, replace
from datetime import date, time

from apps.resources.models import Location

from .models import OccasionalActivity, RecurringActivity, TemporaryModification


@dataclass(frozen=True)
class LocalOccurrence:
    """An activity on a date, both in the activity's own time zone."""

    activity: RecurringActivity | OccasionalActivity
    date: date
    start_time: time
    duration_s: int
    location: Location | None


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
