from datetime import date, datetime, time, timedelta

from django.conf import settings
from django.contrib.postgres.fields import ArrayField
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


MIDNIGHT = time(0, 0)


class ResourceAvailability(OwnedModel):
    """A rule about when one location or one piece of equipment can be used.

    Dates and times are civil: they carry no time zone of their own.
    """

    location = models.ForeignKey(
        Location, null=True, blank=True, on_delete=models.CASCADE, related_name="%(class)ss"
    )
    equipment_item = models.ForeignKey(
        EquipmentItem, null=True, blank=True, on_delete=models.CASCADE, related_name="%(class)ss"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        ordering = ["id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(location__isnull=False, equipment_item__isnull=True)
                | models.Q(location__isnull=True, equipment_item__isnull=False),
                name="%(class)s_single_resource",
            )
        ]


class AvailabilityWindow(ResourceAvailability):
    """Hours of the week in which a resource is available, optionally within a period.

    The hours are `[starts_at, ends_at)`, where an `ends_at` of 00:00 is the end of the day.
    The validity dates are both inclusive, and a missing one leaves that side open.
    """

    class Weekday(models.IntegerChoices):
        """ISO weekdays, as in `date.isoweekday()`."""

        MONDAY = 1, "Monday"
        TUESDAY = 2, "Tuesday"
        WEDNESDAY = 3, "Wednesday"
        THURSDAY = 4, "Thursday"
        FRIDAY = 5, "Friday"
        SATURDAY = 6, "Saturday"
        SUNDAY = 7, "Sunday"

    weekdays = ArrayField(models.PositiveSmallIntegerField(choices=Weekday.choices))
    starts_at = models.TimeField()
    ends_at = models.TimeField()
    valid_from = models.DateField(null=True, blank=True)
    valid_until = models.DateField(null=True, blank=True)

    class Meta(ResourceAvailability.Meta):
        constraints = [
            *ResourceAvailability.Meta.constraints,
            models.CheckConstraint(
                condition=models.Q(weekdays__len__gt=0, weekdays__contained_by=[1, 2, 3, 4, 5, 6, 7]),
                name="availability_window_weekdays",
            ),
            models.CheckConstraint(
                condition=models.Q(ends_at__gt=models.F("starts_at")) | models.Q(ends_at=MIDNIGHT),
                name="availability_window_hours_order",
            ),
            models.CheckConstraint(
                condition=models.Q(valid_from__isnull=True)
                | models.Q(valid_until__isnull=True)
                | models.Q(valid_until__gte=models.F("valid_from")),
                name="availability_window_validity_order",
            ),
        ]

    def covers(self, local_moment: datetime) -> bool:
        """Tell whether the window is open at a moment given in the athlete's local time."""
        day, hour = local_moment.date(), local_moment.time()
        return (
            day.isoweekday() in self.weekdays
            and (self.valid_from or date.min) <= day <= (self.valid_until or date.max)
            and self.starts_at <= hour
            and (self.ends_at == MIDNIGHT or hour < self.ends_at)
        )

    def overlaps(self, other: "AvailabilityWindow") -> bool:
        """Tell whether both windows cover a same moment of a same date."""
        if not (self.starts_before_end_of(other) and other.starts_before_end_of(self)):
            return False
        weekdays = set(self.weekdays) & set(other.weekdays)
        first = max(self.valid_from or date.min, other.valid_from or date.min)
        last = min(self.valid_until or date.max, other.valid_until or date.max)
        # A week holds every weekday, but a shorter shared period may miss the common ones.
        shared_days = min((last - first).days + 1, 7)
        return any((first + timedelta(days=offset)).isoweekday() in weekdays for offset in range(shared_days))

    def starts_before_end_of(self, other: "AvailabilityWindow") -> bool:
        return other.ends_at == MIDNIGHT or self.starts_at < other.ends_at

    def conflicts(self) -> list["AvailabilityWindow"]:
        """Return the stored windows of the same resource that overlap this one."""
        windows = AvailabilityWindow.objects.filter(location=self.location, equipment_item=self.equipment_item)
        return [window for window in windows.exclude(pk=self.pk) if self.overlaps(window)]


class AvailabilityException(ResourceAvailability):
    """Whole days, both inclusive, in which a resource is unavailable despite its windows."""

    starts_on = models.DateField()
    ends_on = models.DateField()
    reason = models.CharField(max_length=200, blank=True)

    class Meta(ResourceAvailability.Meta):
        constraints = [
            *ResourceAvailability.Meta.constraints,
            models.CheckConstraint(
                condition=models.Q(ends_on__gte=models.F("starts_on")),
                name="availability_exception_dates_order",
            ),
        ]

    def covers(self, day: date) -> bool:
        return self.starts_on <= day <= self.ends_on
