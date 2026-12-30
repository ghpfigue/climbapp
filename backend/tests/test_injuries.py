from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from apps.consents.models import ConsentType
from apps.consents.notices import CURRENT_NOTICES
from apps.consents.services import grant_consent, revoke_consent
from apps.profile.models import Injury
from apps.profile.services import (
    HealthDataConsentRequired,
    current_movement_restrictions,
)

CORDOBA = ZoneInfo("America/Argentina/Cordoba")


pytestmark = pytest.mark.django_db

LIST_URL = "/api/profile/injuries"
INJURY_DATA = {
    "description": "Dolor en el hombro derecho al traccionar.",
    "body_zone": "shoulder",
    "severity": "moderate",
    "status": "active",
    "restricted_movement_patterns": ["pull", "hang"],
}


@pytest.fixture
def athlete(client):
    user = get_user_model().objects.create_user(username="athlete")
    client.force_login(user)
    return user


def authorize(owner):
    return grant_consent(
        owner,
        ConsentType.HEALTH_DATA,
        CURRENT_NOTICES[ConsentType.HEALTH_DATA].version,
    )


def post_injury(client, data=None, **kwargs):
    return client.post(
        LIST_URL,
        data or INJURY_DATA,
        content_type="application/json",
        **kwargs,
    )


def detail_url(injury):
    return f"{LIST_URL}/{injury.pk}"


def parse_timestamp(value: str) -> datetime:
    timestamp = parse_datetime(value)
    assert timestamp is not None
    return timestamp


def test_health_consent_is_requested_before_saving_or_processing_injuries(client, athlete):
    response = post_injury(client)

    assert response.status_code == 403
    assert response.json() == {
        "detail": "Grant health data consent before managing injuries.",
        "code": "health_data_consent_required",
        "consent_type": "health_data",
    }
    assert not Injury.objects.exists()

    authorize(athlete)
    response = post_injury(client)
    assert response.status_code == 201
    injury = Injury.objects.get(owner=athlete)

    revoke_consent(athlete, ConsentType.HEALTH_DATA)
    response = client.patch(
        detail_url(injury),
        {"status": "resolved"},
        content_type="application/json",
    )
    assert response.status_code == 403
    assert client.get(LIST_URL).status_code == 403
    injury.refresh_from_db()
    assert injury.status == Injury.Status.ACTIVE
    with pytest.raises(HealthDataConsentRequired):
        current_movement_restrictions(athlete)


def test_saves_zone_severity_status_and_patterns_for_the_validator(client, athlete):
    authorize(athlete)

    response = post_injury(client)

    assert response.status_code == 201
    data = response.json()
    injury = Injury.objects.get(owner=athlete)
    assert data["id"] == injury.pk
    assert all(data[field] == value for field, value in INJURY_DATA.items())
    assert data["resolved_at"] is None
    assert injury.description == INJURY_DATA["description"]
    assert injury.body_zone == Injury.BodyZone.SHOULDER
    assert injury.severity == Injury.Severity.MODERATE
    assert injury.status == Injury.Status.ACTIVE
    assert injury.restricted_movement_patterns == ["pull", "hang"]
    assert current_movement_restrictions(athlete) == [
        {
            "injury_id": injury.pk,
            "body_zone": "shoulder",
            "severity": "moderate",
            "status": "active",
            "restricted_movement_patterns": ["pull", "hang"],
        }
    ]


def test_resolution_keeps_injury_in_history_and_records_status_dates(client, athlete):
    authorize(athlete)
    injury = Injury.objects.get(pk=post_injury(client).json()["id"])
    original_created_at = injury.created_at
    original_status_changed_at = injury.status_changed_at

    response = client.patch(
        detail_url(injury),
        {"status": "recovering"},
        content_type="application/json",
    )
    assert response.status_code == 200
    recovering = response.json()
    assert recovering["status"] == "recovering"
    assert recovering["resolved_at"] is None
    assert parse_timestamp(recovering["status_changed_at"]) > original_status_changed_at

    response = client.patch(
        detail_url(injury),
        {"status": "resolved"},
        content_type="application/json",
    )
    assert response.status_code == 200
    resolved = response.json()
    assert resolved["status"] == "resolved"
    assert resolved["created_at"] == timezone.localtime(original_created_at, CORDOBA).isoformat()
    assert parse_timestamp(resolved["status_changed_at"]) > parse_timestamp(
        recovering["status_changed_at"]
    )
    assert resolved["resolved_at"] == resolved["status_changed_at"]

    response = client.patch(
        detail_url(injury),
        {"description": "Resuelta; se conserva como antecedente."},
        content_type="application/json",
    )
    assert response.status_code == 200
    assert response.json()["resolved_at"] == resolved["resolved_at"]
    assert response.json()["status_changed_at"] == resolved["status_changed_at"]
    assert client.get(LIST_URL, {"status": "resolved"}).json() == [response.json()]
    assert current_movement_restrictions(athlete) == []


def test_history_and_updates_are_scoped_to_the_authenticated_athlete(client, athlete):
    authorize(athlete)
    own = Injury.objects.create(
        owner=athlete,
        description="Lesión propia",
        body_zone=Injury.BodyZone.KNEE,
        severity=Injury.Severity.MILD,
        restricted_movement_patterns=[Injury.MovementPattern.SQUAT],
    )
    other = get_user_model().objects.create_user(username="other")
    foreign = Injury.objects.create(
        owner=other,
        description="Lesión ajena",
        body_zone=Injury.BodyZone.ELBOW,
        severity=Injury.Severity.SEVERE,
        restricted_movement_patterns=[Injury.MovementPattern.GRIP],
    )

    response = client.get(LIST_URL)
    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [own.pk]
    assert client.get(LIST_URL, {"status": "active"}).json() == response.json()
    assert client.get(LIST_URL, {"status": "resolved"}).json() == []
    assert client.get(LIST_URL, {"status": "unknown"}).status_code == 400
    assert client.get(detail_url(foreign)).status_code == 404
    assert (
        client.patch(
            detail_url(foreign),
            {"severity": "mild"},
            content_type="application/json",
        ).status_code
        == 404
    )
    foreign.refresh_from_db()
    assert foreign.severity == Injury.Severity.SEVERE


def test_rejects_invalid_injury_data_without_saving(client, athlete):
    authorize(athlete)
    response = post_injury(
        client,
        {
            "description": "",
            "body_zone": "unknown",
            "severity": "extreme",
            "status": "unknown",
            "restricted_movement_patterns": ["unknown"],
        },
    )

    assert response.status_code == 400
    assert set(response.json()) == {
        "description",
        "body_zone",
        "severity",
        "status",
        "restricted_movement_patterns",
    }
    assert not Injury.objects.exists()


def test_injury_endpoints_require_authentication_and_csrf(athlete):
    anonymous = Client()
    assert anonymous.get(LIST_URL).status_code == 401
    assert post_injury(anonymous).status_code == 401

    authorize(athlete)
    browser = Client(enforce_csrf_checks=True)
    browser.force_login(athlete)
    assert post_injury(browser).status_code == 403
    csrf_token = browser.get("/api/auth/csrf").json()["csrf_token"]
    assert (
        post_injury(browser, headers={"X-CSRFToken": csrf_token}).status_code == 201
    )
