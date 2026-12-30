from django.db import models

from apps.identity.models import OwnedModel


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
