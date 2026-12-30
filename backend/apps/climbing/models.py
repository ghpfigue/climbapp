from django.contrib.postgres.fields import ArrayField
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from apps.identity.models import OwnedModel
from apps.resources.models import Location


DEFAULT_SOURCE = "manual"


class ClimbingSession(OwnedModel):
    class Environment(models.TextChoices):
        INDOOR = "indoor", "Indoor"
        OUTDOOR = "outdoor", "Outdoor"

    class Discipline(models.TextChoices):
        BOULDER = "boulder", "Boulder"
        SPORT = "sport", "Sport"
        TRAD = "trad", "Traditional"
        SPEED = "speed", "Speed"

    date = models.DateField()
    location = models.ForeignKey(
        Location,
        on_delete=models.RESTRICT,
        related_name="climbing_sessions",
    )
    environment = models.CharField(max_length=8, choices=Environment.choices)
    disciplines = ArrayField(models.CharField(max_length=8, choices=Discipline.choices))
    duration_s = models.IntegerField(validators=[MinValueValidator(0)])
    rpe = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(10)],
    )
    source = models.CharField(max_length=64, default=DEFAULT_SOURCE)
    external_id = models.CharField(max_length=255, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(duration_s__gte=0),
                name="climbing_session_duration_non_negative",
            ),
            models.CheckConstraint(
                condition=models.Q(rpe__isnull=True) | models.Q(rpe__range=(1, 10)),
                name="climbing_session_rpe_range",
            ),
            models.UniqueConstraint(
                fields=["owner", "source", "external_id"],
                condition=models.Q(external_id__isnull=False),
                name="climbing_session_unique_external",
            ),
        ]
