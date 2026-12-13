from django.conf import settings
from django.db import models


class OwnedModel(models.Model):
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="+",
    )

    class Meta:
        abstract = True


class AuditEvent(models.Model):
    class Action(models.TextChoices):
        CONSENT_CHANGE = "consent.change", "Consent changed"
        DATA_EXPORT = "data.export", "Data exported"
        DATA_DELETION = "data.deletion", "Data deleted"
        AI_PROPOSAL_APPROVAL = "ai_proposal.approval", "AI proposal approved"

    class Result(models.TextChoices):
        SUCCESS = "success", "Success"
        FAILURE = "failure", "Failure"
        DENIED = "denied", "Denied"

    # Keep the audit trail when either account is deleted; the references retain its minimal identity.
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    owner_reference = models.CharField(max_length=255)
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        on_delete=models.SET_NULL,
        related_name="+",
    )
    actor_reference = models.CharField(max_length=255)
    action = models.CharField(max_length=32, choices=Action.choices)
    resource = models.CharField(max_length=255)
    result = models.CharField(max_length=16, choices=Result.choices, default=Result.SUCCESS)
    correlation_id = models.CharField(max_length=128, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ("-created_at", "-pk")
        indexes = [models.Index(fields=("owner", "-created_at"), name="audit_owner_created_idx")]
