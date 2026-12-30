from datetime import UTC, date, datetime, time, timedelta

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.test import APIClient

from apps.activity.models import GeneralActivity
from apps.scheduling.models import (
    OccasionalActivity,
    OccurrenceCompletion,
    RecurringActivity,
    TemporaryModification,
)


ACTIVITIES_URL = "/api/activity/activities"
OCCURRENCES_URL = "/api/schedule/occurrences"
# December 7, 2026 is a Monday.
MONDAY = date(2026, 12, 7)
NEXT_MONDAY = MONDAY + timedelta(days=7)
RUN = {
    "type": "running",
    "date": "2026-12-07",
    "duration_s": 2700,
    "distance_m": "8250.50",
    "rpe": 6,
}
SCHEDULED = {
    "type": "cardio",
    "start_time": time(18),
    "time_zone": "UTC",
    "duration_s": 3600,
    "flexibility": "flexible",
}

pytestmark = pytest.mark.django_db(transaction=True)


@pytest.fixture(autouse=True)
def today(monkeypatch):
    now = datetime(2026, 12, 20, 12, tzinfo=UTC)
    monkeypatch.setattr(timezone, "now", lambda: now)


@pytest.fixture
def athlete():
    return create_athlete("athlete")


@pytest.fixture
def client(athlete):
    return client_for(athlete)


@pytest.fixture
def rule(athlete):
    return RecurringActivity.objects.create(
        owner=athlete, weekdays=[1], starts_on=MONDAY, **SCHEDULED
    )


@pytest.fixture
def outing(athlete):
    return OccasionalActivity.objects.create(owner=athlete, date=MONDAY, **SCHEDULED)


def create_athlete(username):
    return get_user_model().objects.create_user(
        username=username, password="Athlete passphrase 35!"
    )


def client_for(user):
    client = APIClient()
    client.force_login(user)
    return client


def create(client, **changes):
    return client.post(ACTIVITIES_URL, RUN | changes, format="json")


def patch(client, activity_id, **changes):
    return client.patch(f"{ACTIVITIES_URL}/{activity_id}", changes, format="json")


def recurring(rule, day=MONDAY):
    return {
        "recurring_activity": rule.pk,
        "occasional_activity": None,
        "date": day.isoformat(),
    }


def occasional(activity, day=MONDAY):
    return {
        "recurring_activity": None,
        "occasional_activity": activity.pk,
        "date": day.isoformat(),
    }


def completed_dates(client):
    response = client.get(
        OCCURRENCES_URL, {"starts_on": "2026-12-01", "ends_on": "2026-12-31"}
    )
    assert response.status_code == 200
    return [
        item["occurrence"]["date"] for item in response.json() if item["is_completed"]
    ]


def test_saved_activity_stays_in_the_athletes_history(athlete, client):
    response = create(client, owner=athlete.pk + 100)

    assert response.status_code == 201
    payload = response.json()
    assert payload.items() >= (RUN | {"owner": athlete.pk}).items()
    assert payload["provenance"] == "self_reported"
    assert (payload["source"], payload["external_id"]) == ("manual", None)
    assert payload["occurrence"] is None
    assert client.get(ACTIVITIES_URL).json() == [payload]


def test_distance_and_intensity_can_be_unknown(client):
    data = {key: RUN[key] for key in ("type", "date", "duration_s")}

    payload = client.post(ACTIVITIES_URL, data, format="json").json()

    assert (payload["distance_m"], payload["rpe"]) == (None, None)


@pytest.mark.parametrize(
    "provenance", ["self_reported", "measured", "imported", "calculated", "estimated"]
)
def test_keeps_the_provenance(client, provenance):
    response = create(client, provenance=provenance)

    assert response.status_code == 201
    assert response.json()["provenance"] == provenance


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("type", "unknown"),
        ("date", "2026-12-21"),
        ("duration_s", 0),
        ("distance_m", "-1"),
        ("rpe", 0),
        ("rpe", 11),
        ("provenance", "unknown"),
        ("source", ""),
        ("external_id", ""),
    ],
)
def test_rejects_invalid_values(client, field, value):
    response = create(client, **{field: value})

    assert response.status_code == 400
    assert set(response.json()) == {field}
    assert not GeneralActivity.objects.exists()


def test_rejects_duplicates_by_source_and_external_id(client):
    imported = {"source": "strava", "external_id": "42", "provenance": "imported"}
    first = create(client, **imported).json()

    response = create(client, **imported)

    assert response.status_code == 400
    assert response.json() == {"external_id": ["Esta actividad ya está registrada."]}
    assert GeneralActivity.objects.count() == 1

    # Editing the activity itself is not a duplicate; taking another's identity is.
    assert patch(client, first["id"], external_id="42", rpe=7).status_code == 200
    second = create(client, **imported | {"source": "garmin"})
    assert second.status_code == 201
    assert patch(client, second.json()["id"], source="strava").status_code == 400
    assert create(client_for(create_athlete("other")), **imported).status_code == 201


def test_activities_without_external_id_are_not_duplicates(client):
    assert create(client).status_code == 201
    assert create(client).status_code == 201


def test_completes_only_the_linked_recurring_occurrence(client, rule):
    response = create(client, occurrence=recurring(rule))

    assert response.status_code == 201
    assert response.json()["occurrence"] == recurring(rule)
    assert completed_dates(client) == ["2026-12-07"]


def test_occasional_activity_stays_completed_when_its_date_is_edited(client, outing):
    activity = create(client, occurrence=occasional(outing)).json()
    assert activity["occurrence"] == occasional(outing)
    assert completed_dates(client) == ["2026-12-07"]

    outing.date = date(2026, 12, 8)
    outing.save()

    assert completed_dates(client) == ["2026-12-08"]
    stored = client.get(f"{ACTIVITIES_URL}/{activity['id']}").json()
    assert stored["occurrence"] == occasional(outing, outing.date)


def test_an_occurrence_is_completed_once(client, rule, outing):
    for reference in (recurring(rule), occasional(outing)):
        assert create(client, occurrence=reference).status_code == 201
        response = create(client, occurrence=reference)
        assert response.status_code == 400
        assert set(response.json()) == {"occurrence"}

    assert GeneralActivity.objects.count() == 2


def test_rejects_occurrences_that_do_not_take_place(athlete, client, rule, outing):
    TemporaryModification.objects.create(
        owner=athlete, action="cancel", starts_on=NEXT_MONDAY, ends_on=NEXT_MONDAY
    )
    tuesday = MONDAY + timedelta(days=1)

    for reference in (
        recurring(rule, tuesday),
        recurring(rule, NEXT_MONDAY),
        occasional(outing, tuesday),
    ):
        response = create(client, occurrence=reference)
        assert response.status_code == 400
        assert set(response.json()["occurrence"]) == {"date"}
    assert not GeneralActivity.objects.exists()


def test_an_occurrence_reference_names_exactly_one_own_activity(client, rule, outing):
    both = recurring(rule) | {"occasional_activity": outing.pk}
    neither = {"date": "2026-12-07"}
    for reference in (both, neither):
        response = create(client, occurrence=reference)
        assert response.status_code == 400
        assert set(response.json()["occurrence"]) == {"non_field_errors"}

    stranger = client_for(create_athlete("other"))
    for field, reference in (
        ("recurring_activity", recurring(rule)),
        ("occasional_activity", occasional(outing)),
    ):
        response = create(stranger, occurrence=reference)
        assert response.status_code == 400
        assert set(response.json()["occurrence"]) == {field}


def test_editing_the_link_updates_the_schedule(client, rule):
    activity_id = create(client, occurrence=recurring(rule)).json()["id"]

    assert patch(client, activity_id, rpe=8).status_code == 200
    assert completed_dates(client) == ["2026-12-07"]

    response = patch(client, activity_id, occurrence=recurring(rule, NEXT_MONDAY))
    assert response.status_code == 200
    assert completed_dates(client) == ["2026-12-14"]

    response = patch(client, activity_id, occurrence=None)
    assert response.json()["occurrence"] is None
    assert completed_dates(client) == []
    assert not OccurrenceCompletion.objects.exists()


def test_a_later_schedule_change_does_not_block_editing(client, rule):
    activity = create(client, occurrence=recurring(rule)).json()
    rule.weekdays = [2]
    rule.save()

    response = client.put(
        f"{ACTIVITIES_URL}/{activity['id']}", activity | {"rpe": 9}, format="json"
    )

    assert response.status_code == 200
    assert response.json()["occurrence"] == recurring(rule)


def test_deleting_the_activity_reopens_the_occurrence(client, rule):
    activity_id = create(client, occurrence=recurring(rule)).json()["id"]

    assert client.delete(f"{ACTIVITIES_URL}/{activity_id}").status_code == 204

    assert completed_dates(client) == []
    assert create(client, occurrence=recurring(rule)).status_code == 201


def test_deleting_the_scheduled_activity_keeps_the_history(client, rule):
    activity_id = create(client, occurrence=recurring(rule)).json()["id"]

    response = client.delete(f"/api/schedule/recurring-activities/{rule.pk}")

    assert response.status_code == 204
    stored = client.get(f"{ACTIVITIES_URL}/{activity_id}").json()
    assert stored["occurrence"] is None


def test_activities_are_isolated_between_athletes(athlete, assert_owner_isolation):
    own, foreign = (
        GeneralActivity.objects.create(owner=owner, **RUN)
        for owner in (athlete, create_athlete("other"))
    )

    assert_owner_isolation(
        own=own,
        foreign=foreign,
        list_url=ACTIVITIES_URL,
        own_url=f"{ACTIVITIES_URL}/{own.pk}",
        foreign_url=f"{ACTIVITIES_URL}/{foreign.pk}",
        changes=RUN,
    )


def test_account_deletion_removes_only_the_athletes_activities(client, rule):
    create(client, occurrence=recurring(rule))
    foreign = GeneralActivity.objects.create(owner=create_athlete("other"), **RUN)

    response = client.post(
        "/api/auth/delete-account",
        {"password": "Athlete passphrase 35!"},
        format="json",
    )

    assert response.status_code == 204
    assert GeneralActivity.objects.get() == foreign
    assert not OccurrenceCompletion.objects.exists()
