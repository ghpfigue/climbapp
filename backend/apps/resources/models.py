from django.db import models
from django.db.models.deletion import ProtectedError

from apps.identity.models import OwnedModel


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
        except ProtectedError:
            self.archive(using=using)
            return 0, {}
