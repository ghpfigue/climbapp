from uuid import uuid4

from django.db import models

from apps.identity.models import OwnedModel


class PersonalExport(OwnedModel):
    class Status(models.TextChoices):
        PENDING = "pending"
        READY = "ready"
        FAILED = "failed"

    id = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    status = models.CharField(max_length=7, choices=Status.choices, default=Status.PENDING)
    expires_at = models.DateTimeField(db_index=True)
    content = models.TextField(default="", editable=False)
