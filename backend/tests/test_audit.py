from zoneinfo import ZoneInfo

import pytest
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from apps.identity.audit import record_audit_event
from apps.identity.models import AuditEvent

CORDOBA = ZoneInfo("America/Argentina/Cordoba")


pytestmark = pytest.mark.django_db


@pytest.mark.parametrize("action", AuditEvent.Action)
def test_sensitive_actions_create_complete_audit_records(django_user_model, action):
    actor = django_user_model.objects.create_user(username=f"athlete-{action.value}")
    started_at = timezone.now()

    event = record_audit_event(
        actor=actor,
        action=action,
        resource=f"resource:{action.value}",
        correlation_id="request-123",
    )

    assert event.owner == actor
    assert event.owner_reference == str(actor.pk)
    assert event.actor == actor
    assert event.actor_reference == str(actor.pk)
    assert event.action == action
    assert event.resource == f"resource:{action.value}"
    assert event.result == AuditEvent.Result.SUCCESS
    assert event.correlation_id == "request-123"
    assert started_at <= event.created_at <= timezone.now()


def test_owner_only_sees_their_own_audit_events(django_user_model):
    owner = django_user_model.objects.create_user(username="athlete-a")
    other = django_user_model.objects.create_user(username="athlete-b")
    own = record_audit_event(
        actor=owner,
        action=AuditEvent.Action.CONSENT_CHANGE,
        resource="consent:privacy-v1",
    )
    foreign = record_audit_event(
        actor=other,
        action=AuditEvent.Action.DATA_EXPORT,
        resource="export:42",
    )
    client = APIClient()
    list_url = reverse("audit-event-list")

    assert client.get(list_url).status_code == 401

    client.force_login(owner)
    response = client.get(list_url)
    assert response.status_code == 200
    assert response.json() == [
        {
            "id": own.pk,
            "actor": owner.pk,
            "actor_reference": str(owner.pk),
            "action": AuditEvent.Action.CONSENT_CHANGE,
            "resource": "consent:privacy-v1",
            "result": AuditEvent.Result.SUCCESS,
            "correlation_id": "",
            "created_at": timezone.localtime(own.created_at, CORDOBA).isoformat(),
        }
    ]
    assert client.get(reverse("audit-event-detail", args=[own.pk])).status_code == 200
    assert client.get(reverse("audit-event-detail", args=[foreign.pk])).status_code == 404


def test_audit_event_survives_account_deletion_with_stable_references(django_user_model):
    actor = django_user_model.objects.create_user(username="athlete")
    event = record_audit_event(
        actor=actor,
        action=AuditEvent.Action.DATA_DELETION,
        resource=f"account:{actor.pk}",
    )
    account_reference = str(actor.pk)

    actor.delete()

    event.refresh_from_db()
    assert event.owner_id is None
    assert event.actor_id is None
    assert event.owner_reference == account_reference
    assert event.actor_reference == account_reference
    assert event.action == AuditEvent.Action.DATA_DELETION


def test_audit_events_cannot_be_created_modified_or_deleted_via_api(django_user_model):
    actor = django_user_model.objects.create_user(username="athlete")
    event = record_audit_event(
        actor=actor,
        action=AuditEvent.Action.AI_PROPOSAL_APPROVAL,
        resource="ai-proposal:17",
    )
    client = APIClient()
    client.force_login(actor)
    list_url = reverse("audit-event-list")
    detail_url = reverse("audit-event-detail", args=[event.pk])
    changes = {"action": AuditEvent.Action.DATA_DELETION, "resource": "account:other"}

    assert client.post(list_url, changes, format="json").status_code == 405
    assert client.put(detail_url, changes, format="json").status_code == 405
    assert client.patch(detail_url, changes, format="json").status_code == 405
    assert client.delete(detail_url).status_code == 405

    event.refresh_from_db()
    assert AuditEvent.objects.count() == 1
    assert event.action == AuditEvent.Action.AI_PROPOSAL_APPROVAL
    assert event.resource == "ai-proposal:17"
