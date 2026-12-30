from datetime import date

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.climbing.models import ClimbingSession
from apps.resources.models import Location


SESSIONS_URL = "/api/climbing/sessions"
SESSION_DATA = {
    "date": "2026-12-20",
    "environment": ClimbingSession.Environment.INDOOR,
    "disciplines": [
        ClimbingSession.Discipline.BOULDER,
        ClimbingSession.Discipline.SPORT,
    ],
    "duration_s": 5400,
    "rpe": 7,
}

pytestmark = pytest.mark.django_db(transaction=True)


@pytest.fixture
def athlete():
    return get_user_model().objects.create_user(
        username="athlete", password="Athlete passphrase 35!"
    )


@pytest.fixture
def athlete_client(athlete):
    client = APIClient()
    client.force_login(athlete)
    return client


@pytest.fixture
def location(athlete):
    return Location.objects.create(
        owner=athlete,
        name="Rocódromo",
        type=Location.Type.CLIMBING_GYM,
    )


def create_session(client, location, data=None):
    return client.post(
        SESSIONS_URL,
        {"location": location.pk, **(data or SESSION_DATA)},
        format="json",
    )


def session_url(session):
    return f"{SESSIONS_URL}/{session.pk}"


def test_creates_session_and_keeps_it_in_the_athletes_history(
    athlete, athlete_client, location
):
    response = create_session(
        athlete_client,
        location,
        SESSION_DATA | {"owner": athlete.pk + 100},
    )

    assert response.status_code == 201
    payload = response.json()
    session = ClimbingSession.objects.get(pk=payload["id"])
    assert session.owner == athlete
    assert session.date == date(2026, 12, 20)
    assert session.location == location
    assert session.environment == ClimbingSession.Environment.INDOOR
    assert session.disciplines == SESSION_DATA["disciplines"]
    assert session.duration_s == 5400
    assert session.rpe == 7
    assert session.source == "manual"
    assert session.external_id is None
    assert payload["owner"] == athlete.pk
    assert athlete_client.get(SESSIONS_URL).json() == [payload]
    assert athlete_client.get(session_url(session)).json() == payload


def test_external_identity_deduplicates_sessions_per_owner_and_source(
    athlete, athlete_client, location
):
    imported = SESSION_DATA | {"source": "thecrag", "external_id": "route-log-42"}

    assert create_session(athlete_client, location, imported).status_code == 201
    response = create_session(athlete_client, location, imported)

    assert response.status_code == 400
    assert set(response.json()) == {"external_id"}
    assert ClimbingSession.objects.filter(owner=athlete).count() == 1

    response = create_session(
        athlete_client,
        location,
        imported | {"source": "another-provider"},
    )
    assert response.status_code == 201

    other = get_user_model().objects.create_user(
        username="other", password="Athlete passphrase 35!"
    )
    other_location = Location.objects.create(
        owner=other,
        name="Otro rocódromo",
        type=Location.Type.CLIMBING_GYM,
    )
    other_client = APIClient()
    other_client.force_login(other)
    assert create_session(other_client, other_location, imported).status_code == 201


def test_sessions_without_external_identity_are_not_deduplicated(
    athlete_client, location
):
    assert create_session(athlete_client, location).status_code == 201
    assert create_session(athlete_client, location).status_code == 201
    assert ClimbingSession.objects.count() == 2


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("duration_s", -1),
        ("disciplines", []),
        ("disciplines", ["unknown"]),
        ("rpe", 0),
        ("rpe", 11),
    ],
)
def test_rejects_invalid_session_values(athlete_client, location, field, value):
    response = create_session(
        athlete_client,
        location,
        SESSION_DATA | {field: value},
    )

    assert response.status_code == 400
    assert set(response.json()) == {field}
    assert not ClimbingSession.objects.exists()


def test_rejects_foreign_or_archived_locations(athlete, athlete_client, location):
    other = get_user_model().objects.create_user(
        username="other", password="Athlete passphrase 35!"
    )
    foreign_location = Location.objects.create(
        owner=other,
        name="Sector privado",
        type=Location.Type.OUTDOOR,
    )

    response = create_session(athlete_client, foreign_location)
    assert response.status_code == 400
    assert set(response.json()) == {"location"}

    location.archive()
    response = create_session(athlete_client, location)
    assert response.status_code == 400
    assert set(response.json()) == {"location"}
    assert not ClimbingSession.objects.exists()


def test_session_access_is_isolated_between_users(
    athlete, location, assert_owner_isolation
):
    other = get_user_model().objects.create_user(
        username="other", password="Athlete passphrase 35!"
    )
    other_location = Location.objects.create(
        owner=other,
        name="Sector",
        type=Location.Type.OUTDOOR,
    )
    own = ClimbingSession.objects.create(
        owner=athlete,
        location=location,
        **SESSION_DATA,
    )
    foreign = ClimbingSession.objects.create(
        owner=other,
        location=other_location,
        **SESSION_DATA,
    )

    assert_owner_isolation(
        own=own,
        foreign=foreign,
        list_url=SESSIONS_URL,
        own_url=session_url(own),
        foreign_url=session_url(foreign),
        changes=SESSION_DATA | {"location": location.pk},
    )


def test_deleting_a_referenced_location_archives_it_and_preserves_history(
    athlete, athlete_client, location
):
    session = ClimbingSession.objects.create(
        owner=athlete,
        location=location,
        **SESSION_DATA,
    )

    response = athlete_client.delete(f"/api/locations/{location.pk}")

    assert response.status_code == 204
    location.refresh_from_db()
    assert location.is_archived is True
    assert athlete_client.get(session_url(session)).json()["location"] == location.pk


def test_account_deletion_removes_only_the_athletes_sessions_and_locations(
    athlete, athlete_client, location
):
    other = get_user_model().objects.create_user(
        username="other", password="Athlete passphrase 35!"
    )
    other_location = Location.objects.create(
        owner=other, name="Sector", type=Location.Type.OUTDOOR
    )
    details = {**SESSION_DATA, "date": date(2026, 12, 20)}
    ClimbingSession.objects.create(owner=athlete, location=location, **details)
    foreign = ClimbingSession.objects.create(
        owner=other, location=other_location, **details
    )

    response = athlete_client.post(
        "/api/auth/delete-account",
        {"password": "Athlete passphrase 35!"},
        format="json",
    )

    assert response.status_code == 204
    assert not get_user_model().objects.filter(pk=athlete.pk).exists()
    assert ClimbingSession.objects.get() == foreign
    assert Location.objects.get() == other_location
