import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.climbing.models import ClimbingSession
from apps.resources.models import Location


LOCATIONS_URL = "/api/locations"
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


def location_url(location):
    return f"{LOCATIONS_URL}/{location.pk}"


@pytest.mark.parametrize("location_type", Location.Type.values)
def test_creates_location_for_authenticated_user(
    athlete, athlete_client, location_type
):
    response = athlete_client.post(
        LOCATIONS_URL,
        {"name": "Mi lugar", "type": location_type, "owner": athlete.pk + 100},
        format="json",
    )

    assert response.status_code == 201
    location = Location.objects.get(pk=response.json()["id"])
    assert location.owner == athlete
    assert location.name == "Mi lugar"
    assert location.type == location_type
    assert location.is_archived is False
    assert response.json()["owner"] == athlete.pk


def test_deletes_location_without_activity_references(athlete, athlete_client):
    location = Location.objects.create(
        owner=athlete, name="Casa", type=Location.Type.HOME
    )

    response = athlete_client.delete(location_url(location))

    assert response.status_code == 204
    assert not Location.objects.filter(pk=location.pk).exists()


def test_archives_location_referenced_by_climbing_sessions(athlete, athlete_client):
    location = Location.objects.create(
        owner=athlete, name="Rocódromo", type=Location.Type.CLIMBING_GYM
    )
    session = ClimbingSession.objects.create(
        owner=athlete,
        location=location,
        date="2026-12-20",
        environment=ClimbingSession.Environment.INDOOR,
        disciplines=[ClimbingSession.Discipline.BOULDER],
        duration_s=3600,
    )

    response = athlete_client.delete(location_url(location))

    assert response.status_code == 204
    location.refresh_from_db()
    assert location.is_archived is True
    assert ClimbingSession.objects.filter(pk=session.pk, location=location).exists()
    assert athlete_client.get(location_url(location)).json()["is_archived"] is True


def test_location_access_is_isolated_between_users(athlete, assert_owner_isolation):
    other = get_user_model().objects.create_user(
        username="other", password="Athlete passphrase 35!"
    )
    own = Location.objects.create(owner=athlete, name="Casa", type=Location.Type.HOME)
    foreign = Location.objects.create(
        owner=other, name="Sector", type=Location.Type.OUTDOOR
    )

    assert_owner_isolation(
        own=own,
        foreign=foreign,
        list_url=LOCATIONS_URL,
        own_url=location_url(own),
        foreign_url=location_url(foreign),
        changes={"name": "Sector actualizado", "type": Location.Type.OUTDOOR},
    )
