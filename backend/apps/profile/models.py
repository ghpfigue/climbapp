from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.utils.translation import gettext_lazy as _


def validate_iana_time_zone(value):
    try:
        ZoneInfo(value)
    except (ValueError, ZoneInfoNotFoundError):
        raise ValidationError(
            _("Enter a valid IANA time zone."), code="invalid_time_zone"
        ) from None


class AthleteProfile(models.Model):
    class Language(models.TextChoices):
        SPANISH = "es", _("Spanish")
        ENGLISH = "en", _("English")

    class UnitSystem(models.TextChoices):
        METRIC = "metric", _("Metric")
        IMPERIAL = "imperial", _("Imperial")

    class BoulderGradeSystem(models.TextChoices):
        FONTAINEBLEAU = "fontainebleau", _("Fontainebleau")
        V_SCALE = "v_scale", _("V scale")

    class SportGradeSystem(models.TextChoices):
        FRENCH = "french", _("French")
        UIAA = "uiaa", "UIAA"
        YOSEMITE_DECIMAL = "yds", "YDS"

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="athlete_profile",
    )
    language = models.CharField(
        max_length=2,
        choices=Language,
        default=Language.SPANISH,
    )
    time_zone = models.CharField(
        max_length=64,
        default="America/Argentina/Cordoba",
        validators=[validate_iana_time_zone],
    )
    unit_system = models.CharField(
        max_length=8,
        choices=UnitSystem,
        default=UnitSystem.METRIC,
    )
    boulder_grade_system = models.CharField(
        max_length=16,
        choices=BoulderGradeSystem,
        default=BoulderGradeSystem.FONTAINEBLEAU,
    )
    sport_grade_system = models.CharField(
        max_length=8,
        choices=SportGradeSystem,
        default=SportGradeSystem.FRENCH,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
