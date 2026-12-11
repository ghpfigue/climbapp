from rest_framework import serializers
from rest_framework.viewsets import ReadOnlyModelViewSet

from .models import AuditEvent


def record_audit_event(
    *,
    actor,
    action: AuditEvent.Action,
    resource: str,
    owner=None,
    result: AuditEvent.Result = AuditEvent.Result.SUCCESS,
    correlation_id: str = "",
) -> AuditEvent:
    """Persist the minimum trace of a sensitive action within the caller's transaction."""
    owner = owner or actor
    return AuditEvent.objects.create(
        owner=owner,
        owner_reference=str(owner.pk),
        actor=actor,
        actor_reference=str(actor.pk),
        action=action,
        resource=resource,
        result=result,
        correlation_id=correlation_id,
    )


class AuditEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditEvent
        fields = (
            "id",
            "actor",
            "actor_reference",
            "action",
            "resource",
            "result",
            "correlation_id",
            "created_at",
        )
        read_only_fields = fields


class AuditEventViewSet(ReadOnlyModelViewSet):
    """Expose audit events only to their owner, never for editing."""

    queryset = AuditEvent.objects.all()
    serializer_class = AuditEventSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if not user.is_authenticated:
            return queryset.none()
        return queryset.filter(owner=user)
