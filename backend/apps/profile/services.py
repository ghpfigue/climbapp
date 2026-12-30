from zoneinfo import ZoneInfo

from django.contrib.auth.base_user import AbstractBaseUser

from apps.consents.models import ConsentType
from apps.consents.services import has_consent

from .models import AthleteProfile, Injury


class HealthDataConsentRequired(Exception):
    pass


def athlete_time_zone(user: AbstractBaseUser) -> ZoneInfo:
    """Return the preferred time zone, or the default one while the athlete has no profile."""
    profile = AthleteProfile.objects.filter(user_id=user.pk).only("time_zone").first() or AthleteProfile()
    return ZoneInfo(profile.time_zone)


def current_movement_restrictions(owner: AbstractBaseUser) -> list[dict]:
    """Return the active injury data needed by the deterministic plan validator."""
    if not has_consent(owner, ConsentType.HEALTH_DATA):
        raise HealthDataConsentRequired

    injuries = Injury.objects.filter(
        owner_id=owner.pk,
        status__in=[Injury.Status.ACTIVE, Injury.Status.RECOVERING],
    ).order_by("id")
    return [
        {
            "injury_id": injury.pk,
            "body_zone": injury.body_zone,
            "severity": injury.severity,
            "status": injury.status,
            "restricted_movement_patterns": injury.restricted_movement_patterns,
        }
        for injury in injuries
    ]
