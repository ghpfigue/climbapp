from django.conf import settings
from django.db import models
from django.db.models.deletion import ProtectedError, RestrictedError

from apps.identity.models import OwnedModel

from .schemas import validate_equipment_schema


class Location(OwnedModel):
    class Type(models.TextChoices):
        HOME = "home", "Home"
        CLIMBING_GYM = "climbing_gym", "Climbing gym"
        GYM = "gym", "Gym"
        OUTDOOR = "outdoor", "Outdoor"
        OTHER = "other", "Other"

    name = models.CharField(max_length=120)
    type = models.CharField(max_length=16, choices=Type.choices)
    is_archived = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["id"]

    def archive(self, using=None):
        if not self.is_archived:
            self.is_archived = True
            self.save(using=using, update_fields=["is_archived", "updated_at"])

    def delete(self, using=None, keep_parents=False):
        try:
            return super().delete(using=using, keep_parents=keep_parents)
        except (ProtectedError, RestrictedError):
            self.archive(using=using)
            return 0, {}


class EquipmentTypeQuerySet(models.QuerySet["EquipmentType"]):
    def visible_to(self, user):
        """Return the catalog types and the user's own ones."""
        if not user.is_authenticated:
            return self.none()
        return self.filter(models.Q(owner__isnull=True) | models.Q(owner=user))


class EquipmentType(models.Model):
    """A kind of equipment, owned by the catalog when `owner` is null."""

    slug = models.SlugField(max_length=64, unique=True)
    name = models.CharField(max_length=120)
    name_en = models.CharField(max_length=120, blank=True)
    description = models.TextField(blank=True)
    description_en = models.TextField(blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.CASCADE,
        related_name="+",
    )
    current_schema = models.ForeignKey(
        "EquipmentTypeSchemaVersion",
        null=True,
        blank=True,
        # RESTRICT keeps the current version, yet lets the deletion of the type remove both.
        on_delete=models.RESTRICT,
        related_name="+",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = EquipmentTypeQuerySet.as_manager()

    class Meta:
        ordering = ["id"]


class EquipmentTypeSchemaVersion(models.Model):
    """An immutable JSON Schema of the properties that a type admits."""

    equipment_type = models.ForeignKey(EquipmentType, on_delete=models.CASCADE, related_name="schema_versions")
    number = models.PositiveIntegerField()
    schema = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["equipment_type", "number"]
        constraints = [
            models.UniqueConstraint(
                fields=["equipment_type", "number"],
                name="equipment_type_unique_schema_number",
            )
        ]

    def clean(self):
        validate_equipment_schema(self.schema)

    def __str__(self):
        return f"{self.equipment_type.slug} v{self.number}"


class EquipmentItem(OwnedModel):
    """A piece of equipment that an athlete has at a location."""

    # RESTRICT keeps referenced rows, yet lets an account deletion remove them along with the item.
    location = models.ForeignKey(Location, on_delete=models.RESTRICT, related_name="equipment_items")
    equipment_type = models.ForeignKey(EquipmentType, on_delete=models.RESTRICT, related_name="+")
    schema_version = models.ForeignKey(EquipmentTypeSchemaVersion, on_delete=models.RESTRICT, related_name="+")
    name = models.CharField(max_length=120, blank=True)
    # Normalized to the canonical units and valid against `schema_version`.
    properties = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["id"]
