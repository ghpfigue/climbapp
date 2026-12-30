from datetime import date, time

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from apps.profile.models import AthleteProfile
from apps.resources.models import Location
from apps.scheduling.models import RecurringActivity


ACTIVITIES_URL = "/api/schedule/recurring-activities"
ACTIVITY_DATA = {
    "type": "climbing",
    "weekdays": [2, 4],
    "starts_on": "2026-12-28",
    "ends_on": "2027-03-31",
    "start_time": "18:30",
    "time_zone": "America/Argentina/Cordoba",
    "duration_s": 5400,
    "flexibility": "fixed",
    "is_locked": False,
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
        owner=athlete, name="Rocódromo", type=Location.Type.CLIMBING_GYM
    )


def create_activity(client, **changes):
    return client.post(ACTIVITIES_URL, ACTIVITY_DATA | changes, format="json")


def activity_url(activity_id):
    return f"{ACTIVITIES_URL}/{activity_id}"


def test_saves_activity_in_the_athletes_schedule(athlete, athlete_client, location):
    response = create_activity(
        athlete_client,
        location=location.pk,
        weekdays=[4, 2, 4],
        owner=athlete.pk + 100,
    )

    assert response.status_code == 201
    payload = response.json()
    activity = RecurringActivity.objects.get(pk=payload["id"])
    assert activity.owner == athlete
    assert activity.type == RecurringActivity.Type.CLIMBING
    assert activity.weekdays == [2, 4]
    assert activity.starts_on == date(2026, 12, 28)
    assert activity.ends_on == date(2027, 3, 31)
    assert activity.start_time == time(18, 30)
    assert activity.time_zone == "America/Argentina/Cordoba"
    assert activity.duration_s == 5400
    assert activity.location == location
    assert activity.flexibility == RecurringActivity.Flexibility.FIXED
    assert activity.is_locked is False
    assert athlete_client.get(ACTIVITIES_URL).json() == [payload]
    assert athlete_client.get(activity_url(activity.pk)).json() == payload


@pytest.mark.parametrize("activity_type", RecurringActivity.Type.values)
def test_accepts_every_activity_type_without_location(athlete_client, activity_type):
    response = create_activity(athlete_client, type=activity_type)

    assert response.status_code == 201
    assert response.json()["type"] == activity_type
    assert response.json()["location"] is None


def test_defaults_come_from_the_athletes_time_zone(athlete, athlete_client):
    AthleteProfile.objects.create(user=athlete, time_zone="Pacific/Kiritimati")
    data = {
        key: value
        for key, value in ACTIVITY_DATA.items()
        if key not in {"starts_on", "ends_on", "time_zone", "is_locked"}
    }

    response = athlete_client.post(ACTIVITIES_URL, data, format="json")

    assert response.status_code == 201
    payload = response.json()
    with timezone.override("Pacific/Kiritimati"):
        assert payload["starts_on"] == timezone.localdate().isoformat()
    assert payload["ends_on"] is None
    assert payload["time_zone"] == "Pacific/Kiritimati"
    assert payload["is_locked"] is False


@pytest.mark.parametrize(
    ("flexibility", "is_locked", "removable", "replaceable", "reschedulable"),
    [
        ("fixed", True, False, False, False),
        ("flexible", True, False, False, False),
        ("fixed", False, True, True, False),
        ("flexible", False, True, True, True),
    ],
)
def test_exposes_what_the_planner_may_change(
    athlete_client, flexibility, is_locked, removable, replaceable, reschedulable
):
    created = create_activity(
        athlete_client, flexibility=flexibility, is_locked=is_locked
    ).json()

    payload = athlete_client.get(activity_url(created["id"])).json()

    assert payload["is_locked"] is is_locked
    assert payload["is_removable"] is removable
    assert payload["is_replaceable"] is replaceable
    assert payload["is_reschedulable"] is reschedulable


def test_athlete_can_edit_unlock_and_delete_a_locked_activity(athlete_client):
    url = activity_url(create_activity(athlete_client, is_locked=True).json()["id"])

    response = athlete_client.patch(
        url, {"start_time": "20:00", "is_locked": False}, format="json"
    )
    assert response.status_code == 200
    assert response.json()["start_time"] == "20:00:00"
    assert response.json()["is_removable"] is True

    assert athlete_client.delete(url).status_code == 204
    assert not RecurringActivity.objects.exists()


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("duration_s", 0),
        ("duration_s", -60),
        ("duration_s", 86401),
        ("duration_s", None),
        ("start_time", "24:00"),
        ("start_time", "18:60"),
        ("start_time", "18:30-03:00"),
        ("start_time", "tarde"),
        ("start_time", None),
        ("weekdays", []),
        ("weekdays", [0]),
        ("weekdays", [8]),
        ("ends_on", "2026-12-27"),
        ("time_zone", "Mars/Olympus"),
        ("type", "unknown"),
        ("flexibility", "unknown"),
    ],
)
def test_rejects_invalid_values_on_create_and_update(athlete_client, field, value):
    response = create_activity(athlete_client, **{field: value})
    assert response.status_code == 400
    assert set(response.json()) == {field}
    assert not RecurringActivity.objects.exists()

    created = create_activity(athlete_client).json()
    url = activity_url(created["id"])
    response = athlete_client.patch(url, {field: value}, format="json")
    assert response.status_code == 400
    assert set(response.json()) == {field}
    assert athlete_client.get(url).json() == created


def test_end_date_error_is_shown_in_spanish(athlete_client):
    response = create_activity(athlete_client, ends_on="2026-12-27")

    assert response.json() == {
        "ends_on": ["La fecha de fin no puede ser anterior a la fecha de inicio."]
    }


def test_rejects_foreign_or_archived_locations(athlete_client, location):
    other = get_user_model().objects.create_user(
        username="other", password="Athlete passphrase 35!"
    )
    foreign = Location.objects.create(
        owner=other, name="Sector privado", type=Location.Type.OUTDOOR
    )
    location.archive()

    for rejected in (foreign, location):
        response = create_activity(athlete_client, location=rejected.pk)
        assert response.status_code == 400
        assert set(response.json()) == {"location"}
    assert not RecurringActivity.objects.exists()


def test_deleting_a_used_location_archives_it(athlete_client, location):
    created = create_activity(athlete_client, location=location.pk).json()

    assert athlete_client.delete(f"/api/locations/{location.pk}").status_code == 204

    location.refresh_from_db()
    assert location.is_archived is True
    assert athlete_client.get(activity_url(created["id"])).json() == created


def test_activities_are_isolated_between_users(athlete, assert_owner_isolation):
    other = get_user_model().objects.create_user(
        username="other", password="Athlete passphrase 35!"
    )
    own = RecurringActivity.objects.create(owner=athlete, **ACTIVITY_DATA)
    foreign = RecurringActivity.objects.create(owner=other, **ACTIVITY_DATA)

    assert_owner_isolation(
        own=own,
        foreign=foreign,
        list_url=ACTIVITIES_URL,
        own_url=activity_url(own.pk),
        foreign_url=activity_url(foreign.pk),
        changes=ACTIVITY_DATA,
    )


def test_deleting_the_account_deletes_its_schedule(athlete, athlete_client, location):
    create_activity(athlete_client, location=location.pk)

    response = athlete_client.post(
        "/api/auth/delete-account", {"password": "Athlete passphrase 35!"}, format="json"
    )

    assert response.status_code == 204
    assert not RecurringActivity.objects.exists()
    assert not Location.objects.exists()
