import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.utils.dateparse import parse_datetime

from apps.consents.models import Consent, ConsentStatus, ConsentType
from apps.consents.notices import CURRENT_NOTICES, ConsentNotice
from apps.consents.services import has_consent


pytestmark = pytest.mark.django_db

LIST_URL = "/api/consents"
GRANT_URL = "/api/consents/grant"
REVOKE_URL = "/api/consents/revoke"


@pytest.fixture
def athlete():
    return get_user_model().objects.create_user(username="athlete")


def states(client):
    response = client.get(LIST_URL)
    assert response.status_code == 200
    return {state["type"]: state for state in response.json()}


def grant(client, consent_type, version):
    return client.post(
        GRANT_URL, {"type": consent_type, "version": version}, content_type="application/json"
    )


@pytest.mark.parametrize("consent_type", list(ConsentType))
def test_grant_records_explicit_version_and_stays_scoped_to_athlete_and_type(client, athlete, consent_type):
    client.force_login(athlete)
    initial = states(client)
    assert initial.keys() == set(ConsentType)
    assert initial[consent_type]["status"] == "not_granted"
    assert not has_consent(athlete, consent_type)

    version = initial[consent_type]["current_version"]
    assert client.post(GRANT_URL, {"type": consent_type}, content_type="application/json").status_code == 400
    response = grant(client, consent_type, version)
    assert response.status_code == 200
    state = response.json()
    record = Consent.objects.get(owner=athlete, type=consent_type)
    assert state["status"] == record.status == ConsentStatus.GRANTED
    assert state["granted_version"] == record.version == version
    assert parse_datetime(state["granted_at"]) == record.granted_at
    assert record.text == initial[consent_type]["text"]
    assert grant(client, consent_type, version).json() == state
    assert Consent.objects.count() == 1
    assert has_consent(athlete, consent_type)
    assert all(not has_consent(athlete, other) for other in ConsentType if other != consent_type)

    other_athlete = get_user_model().objects.create_user(username="other-athlete")
    client.force_login(other_athlete)
    assert states(client)[consent_type]["status"] == "not_granted"
    assert client.post(REVOKE_URL, {"type": consent_type, "owner": athlete.pk}).json()["status"] == "not_granted"
    assert not has_consent(other_athlete, consent_type)
    assert has_consent(athlete, consent_type)


def test_revoke_blocks_processing_and_regrant_keeps_previous_record(client, athlete):
    client.force_login(athlete)
    consent_type = ConsentType.EXTERNAL_AI
    version = states(client)[consent_type]["current_version"]
    assert grant(client, consent_type, version).status_code == 200
    previous = Consent.objects.get(owner=athlete, type=consent_type)

    response = client.post(REVOKE_URL, {"type": consent_type}, content_type="application/json")
    assert response.status_code == 200
    assert response.json()["status"] == ConsentStatus.REVOKED
    previous.refresh_from_db()
    assert previous.status == ConsentStatus.REVOKED
    assert not has_consent(athlete, consent_type)

    assert grant(client, consent_type, version).status_code == 200
    assert has_consent(athlete, consent_type)
    previous.refresh_from_db()
    assert previous.status == ConsentStatus.REVOKED
    assert Consent.objects.filter(owner=athlete, type=consent_type).count() == 2


def test_new_notice_invalidates_prior_grant_and_requires_fresh_confirmation(client, athlete, monkeypatch):
    client.force_login(athlete)
    consent_type = ConsentType.HEALTH_DATA
    notice = CURRENT_NOTICES[consent_type]
    assert grant(client, consent_type, notice.version).status_code == 200
    previous = Consent.objects.get(owner=athlete, type=consent_type)
    updated_notice = ConsentNotice(notice.version + 1, "Texto de consentimiento actualizado.")
    monkeypatch.setitem(CURRENT_NOTICES, consent_type, updated_notice)

    assert not has_consent(athlete, consent_type)
    assert grant(client, consent_type, notice.version).status_code == 409
    state = states(client)[consent_type]
    assert state["status"] == ConsentStatus.OUTDATED
    assert state["current_version"] == updated_notice.version
    assert state["text"] == updated_notice.text
    assert state["granted_version"] == notice.version
    previous.refresh_from_db()
    assert previous.status == ConsentStatus.OUTDATED
    assert previous.text == notice.text

    assert grant(client, consent_type, updated_notice.version).status_code == 200
    assert has_consent(athlete, consent_type)
    assert states(client)[consent_type]["granted_version"] == updated_notice.version
    assert Consent.objects.filter(owner=athlete, type=consent_type).count() == 2


def test_consent_endpoints_require_session_and_mutations_require_csrf(athlete):
    browser = Client(enforce_csrf_checks=True)
    consent_type = ConsentType.HEALTH_DATA
    assert browser.get(LIST_URL).status_code == 401
    assert grant(browser, consent_type, 1).status_code == 401
    assert browser.post(REVOKE_URL, {"type": consent_type}).status_code == 401

    browser.force_login(athlete)
    version = states(browser)[consent_type]["current_version"]
    assert grant(browser, consent_type, version).status_code == 403
    assert browser.post(REVOKE_URL, {"type": consent_type}).status_code == 403
    csrf_token = browser.get("/api/auth/csrf").json()["csrf_token"]
    response = browser.post(
        GRANT_URL,
        {"type": consent_type, "version": version},
        content_type="application/json",
        headers={"X-CSRFToken": csrf_token},
    )
    assert response.status_code == 200
