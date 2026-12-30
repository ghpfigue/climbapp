from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from apps.exercises.models import Exercise
from apps.identity.models import OwnedModel
from shared_kernel.measurements import Provenance


MAX_SESSION_DURATION_S = 24 * 60 * 60


class TrainingPlan(OwnedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        ACTIVE = "active", "Active"
        ARCHIVED = "archived", "Archived"

    class Origin(models.TextChoices):
        MANUAL = "manual", "Manual"
        TEMPLATE = "template", "Template"
        AI = "ai", "AI"

    name = models.CharField(max_length=150)
    description = models.TextField(max_length=2000, blank=True, default="")
    starts_on = models.DateField()
    ends_on = models.DateField()
    status = models.CharField(
        max_length=8, choices=Status.choices, default=Status.DRAFT
    )
    origin = models.CharField(
        max_length=8, choices=Origin.choices, default=Origin.MANUAL
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-starts_on", "-id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(ends_on__gte=models.F("starts_on")),
                name="training_plan_date_range",
            ),
            models.UniqueConstraint(
                fields=["owner"],
                condition=models.Q(status="active"),
                name="training_plan_one_active_per_owner",
            ),
        ]


class PlanPhase(models.Model):
    """A period of a plan. Macrocycles contain mesocycles, which contain microcycles."""

    class Type(models.TextChoices):
        MACROCYCLE = "macrocycle", "Macrocycle"
        MESOCYCLE = "mesocycle", "Mesocycle"
        MICROCYCLE = "microcycle", "Microcycle"

    # The type each phase must be nested in. Macrocycles hang directly from the plan.
    PARENT_TYPES = {
        Type.MACROCYCLE: None,
        Type.MESOCYCLE: Type.MACROCYCLE,
        Type.MICROCYCLE: Type.MESOCYCLE,
    }

    plan = models.ForeignKey(
        TrainingPlan, on_delete=models.CASCADE, related_name="phases"
    )
    parent = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="children",
    )
    type = models.CharField(max_length=10, choices=Type.choices)
    name = models.CharField(max_length=150)
    description = models.TextField(max_length=2000, blank=True, default="")
    starts_on = models.DateField()
    ends_on = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        # Phases that start together are listed from the outermost to the innermost.
        ordering = ["starts_on", "-ends_on", "type", "id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(ends_on__gte=models.F("starts_on")),
                name="plan_phase_date_range",
            ),
            models.CheckConstraint(
                condition=models.Q(type="macrocycle", parent__isnull=True)
                | (~models.Q(type="macrocycle") & models.Q(parent__isnull=False)),
                name="plan_phase_only_macrocycles_are_roots",
            ),
        ]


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
