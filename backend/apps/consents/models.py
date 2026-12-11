from django.conf import settings
from django.db import models


class ConsentType(models.TextChoices):
    HEALTH_DATA = "health_data", "Health data"
    EXTERNAL_AI = "external_ai", "External AI"
    EXTERNAL_AI_SENSITIVE_DATA = "external_ai_sensitive_data", "External AI with sensitive data"


class ConsentStatus(models.TextChoices):
    GRANTED = "granted", "Granted"
    REVOKED = "revoked", "Revoked"
    OUTDATED = "outdated", "Outdated"


class Consent(models.Model):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="+")
    type = models.CharField(max_length=32, choices=ConsentType.choices)
    version = models.PositiveIntegerField()
    text = models.TextField()
    status = models.CharField(max_length=8, choices=ConsentStatus.choices)
    granted_at = models.DateTimeField()
    status_changed_at = models.DateTimeField()

    class Meta:
        indexes = [models.Index(fields=["owner", "type", "-id"], name="consent_latest_idx")]
        constraints = [
            models.UniqueConstraint(
                fields=["owner", "type"],
                condition=models.Q(status=ConsentStatus.GRANTED),
                name="consent_one_grant_per_owner_type",
            ),
        ]
