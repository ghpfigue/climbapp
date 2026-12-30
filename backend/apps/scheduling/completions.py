from django.utils.translation import gettext as _
from rest_framework.serializers import ValidationError

from .models import OccurrenceCompletion
from .occurrences import local_occurrences


def resolve_completion(
    owner, reference: dict, current: OccurrenceCompletion | None = None
) -> OccurrenceCompletion:
    """Completion of the referenced occurrence, unsaved unless it is the current one.

    `reference` comes validated from `CompletedOccurrenceSerializer`. The current one is
    kept even if the schedule changed later and the occurrence no longer takes place.
    Lock the athlete to keep concurrent requests from completing it twice.
    """
    recurring = reference["recurring_activity"]
    occasional = reference["occasional_activity"]
    day = reference["date"]
    if current is not None and (
        current.recurring_activity,
        current.occasional_activity,
        current.date,
    ) == (recurring, occasional, day):
        return current

    activity = recurring or occasional
    if not any(item.activity == activity for item in local_occurrences(owner, day, day)):
        raise ValidationError(
            {"date": _("The activity does not take place on that date.")}
        )

    identity = {
        "recurring_activity": recurring,
        "occasional_activity": occasional,
        "recurring_date": day if recurring else None,
    }
    if OccurrenceCompletion.objects.filter(owner=owner, **identity).exists():
        raise ValidationError(_("This scheduled activity is already recorded as done."))
    return OccurrenceCompletion(owner=owner, **identity)
