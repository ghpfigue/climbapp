from decimal import Decimal

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from apps.identity.models import OwnedModel
from apps.scheduling.models import OccurrenceCompletion
from shared_kernel.measurements import Provenance


DEFAULT_SOURCE = "manual"
PROVENANCE_CHOICES = [
    (Provenance.SELF_REPORTED.value, "Entered manually"),
    (Provenance.MEASURED.value, "Measured by a device"),
    (Provenance.IMPORTED.value, "Imported"),
    (Provenance.CALCULATED.value, "Calculated"),
    (Provenance.ESTIMATED.value, "Estimated"),
]


class GeneralActivity(OwnedModel):
    """Physical activity done outside climbing and training sessions."""

    class Type(models.TextChoices):
        RUNNING = "running", "Running"
        CYCLING = "cycling", "Cycling"
        SWIMMING = "swimming", "Swimming"
        WALKING = "walking", "Walking"
        HIKING = "hiking", "Hiking"
        ROWING = "rowing", "Rowing"
        YOGA = "yoga", "Yoga"
        TEAM_SPORT = "team_sport", "Team sport"
        OTHER_SPORT = "other_sport", "Other sport"

    type = models.CharField(max_length=16, choices=Type.choices)
    date = models.DateField(validators=[MaxValueValidator(timezone.localdate)])
    duration_s = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    distance_m = models.DecimalField(
        max_digits=9,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal("0"))],
    )
    rpe = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(10)],
    )
    provenance = models.CharField(
        max_length=13,
        choices=PROVENANCE_CHOICES,
        default=Provenance.SELF_REPORTED.value,
    )
    source = models.CharField(max_length=64, default=DEFAULT_SOURCE)
    external_id = models.CharField(max_length=255, null=True, blank=True)
    # The history outlives the schedule: deleting the scheduled activity only unlinks it.
    completion = models.OneToOneField(
        OccurrenceCompletion,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(duration_s__gte=1),
                name="general_activity_duration_positive",
            ),
            models.CheckConstraint(
                condition=models.Q(distance_m__isnull=True)
                | models.Q(distance_m__gte=0),
                name="general_activity_distance_non_negative",
            ),
            models.CheckConstraint(
                condition=models.Q(rpe__isnull=True) | models.Q(rpe__range=(1, 10)),
                name="general_activity_rpe_range",
            ),
            models.UniqueConstraint(
                fields=["owner", "source", "external_id"],
                condition=models.Q(external_id__isnull=False),
                name="general_activity_unique_external",
            ),
        ]
