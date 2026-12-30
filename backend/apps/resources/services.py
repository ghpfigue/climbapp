from dataclasses import dataclass
from datetime import datetime

from django.utils import timezone

from apps.profile.services import athlete_time_zone

from .models import EquipmentItem, Location


@dataclass(frozen=True, slots=True)
class AvailableResources:
    """What an athlete can use at a location. An unavailable location offers no equipment."""

    location: Location
    is_available: bool
    equipment_items: tuple[EquipmentItem, ...] = ()


def available_resources(location: Location, moment: datetime) -> AvailableResources:
    """Tell whether the location can be used at that instant, and with which equipment.

    The instant must be aware. It is compared with the stored dates and times in the time zone
    of the location's owner. A piece of equipment also needs its location to be available.
    """
    if timezone.is_naive(moment):
        raise ValueError("The moment must include its time zone.")
    local_moment = moment.astimezone(athlete_time_zone(location.owner))

    if location.is_archived or not _is_accessible(location, local_moment):
        return AvailableResources(location, is_available=False)

    items = location.equipment_items.select_related("equipment_type", "schema_version").prefetch_related(
        "availabilitywindows", "availabilityexceptions"
    )
    return AvailableResources(
        location,
        is_available=True,
        equipment_items=tuple(item for item in items if _is_accessible(item, local_moment)),
    )


def _is_accessible(resource: Location | EquipmentItem, local_moment: datetime) -> bool:
    """Apply the resource's own rules: exceptions win, and having no windows means no weekly limits."""
    if any(exception.covers(local_moment.date()) for exception in resource.availabilityexceptions.all()):
        return False
    windows = resource.availabilitywindows.all()
    return not windows or any(window.covers(local_moment) for window in windows)
