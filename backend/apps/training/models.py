from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from apps.exercises.models import Exercise
from apps.identity.models import OwnedModel
from shared_kernel.measurements import Provenance


MAX_SESSION_DURATION_S = 24 * 60 * 60


class TrainingSession(OwnedModel):
    """What the athlete actually did, whether or not it was planned."""

    # Planned sessions do not exist yet, so this is an unchecked identifier. The name
    # matches the column of a future `planned_session` foreign key.
    planned_session_id = models.BigIntegerField(
        null=True, blank=True, db_index=True, validators=[MinValueValidator(1)]
    )
    date = models.DateField(validators=[MaxValueValidator(timezone.localdate)])
    duration_s = models.PositiveIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(MAX_SESSION_DURATION_S)],
    )
    rpe = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(10)],
    )
    pain_notes = models.TextField(max_length=2000, blank=True, default="")
    # Shared by every value reported in the session, including its sets.
    provenance = models.CharField(
        max_length=13,
        choices=[(kind.value, kind.name) for kind in Provenance],
        default=Provenance.SELF_REPORTED.value,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-date", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(duration_s__isnull=True)
                | models.Q(duration_s__range=(1, MAX_SESSION_DURATION_S)),
                name="training_session_duration_range",
            ),
            models.CheckConstraint(
                condition=models.Q(rpe__isnull=True) | models.Q(rpe__range=(1, 10)),
                name="training_session_rpe_range",
            ),
        ]


class PerformedSet(models.Model):
    session = models.ForeignKey(
        TrainingSession, on_delete=models.CASCADE, related_name="sets"
    )
    exercise = models.ForeignKey(
        Exercise, on_delete=models.RESTRICT, related_name="performed_sets"
    )
    position = models.PositiveSmallIntegerField()
    # Values by parameter code, in canonical units; decimals are stored as strings.
    metrics = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(
                fields=["session", "position"], name="performed_set_unique_position"
            ),
        ]
