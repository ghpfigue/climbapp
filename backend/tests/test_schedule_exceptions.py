from datetime import date, time

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.resources.models import Location
from apps.scheduling.models import (
    OccasionalActivity,
    RecurringActivity,
    TemporaryModification,
)
from apps.scheduling.occurrences import local_occurrences


OCCASIONAL_URL = "/api/schedule/occasional-activities"
MODIFICATIONS_URL = "/api/schedule/temporary-modifications"
OUTING_DATA = {
    "type": "climbing",
    "date": "2027-01-09",
    "start_time": "09:00",
    "time_zone": "America/Argentina/Cordoba",
    "duration_s": 21600,
    "flexibility": "fixed",
}
# Tuesdays and Thursdays; January 5, 2027 is a Tuesday.
TUESDAY, THURSDAY = date(2027, 1, 5), date(2027, 1, 7)
NEXT_TUESDAY, NEXT_THURSDAY = date(2027, 1, 12), date(2027, 1, 14)

pytestmark = pytest.mark.django_db(transaction=True)


@pytest.fixture
def athlete():
    return get_user_model().objects.create_user(
        username="athlete", password="Athlete passphrase 35!"
    )


@pytest.fixture
def other():
    return get_user_model().objects.create_user(
        username="other", password="Athlete passphrase 35!"
    )


@pytest.fixture
def client(athlete):
    client = APIClient()
    client.force_login(athlete)
    return client


@pytest.fixture
def location(athlete):
    return Location.objects.create(
        owner=athlete, name="Rocódromo", type=Location.Type.CLIMBING_GYM
    )


def create_rule(owner, **changes):
    values = {
        "type": "climbing",
        "weekdays": [2, 4],
        "starts_on": date(2026, 12, 28),
        "start_time": time(18, 30),
        "time_zone": "America/Argentina/Cordoba",
        "duration_s": 5400,
        "flexibility": "fixed",
    }
    return RecurringActivity.objects.create(owner=owner, **(values | changes))


@pytest.fixture
def rule(athlete):
    return create_rule(athlete)


def modify(client, rule, **changes):
    data = {
        "recurring_activity": rule and rule.pk,
        "action": "cancel",
        "starts_on": "2027-01-05",
        "ends_on": "2027-01-05",
    }
    return client.post(MODIFICATIONS_URL, data | changes, format="json")


def agenda(owner, first=date(2027, 1, 4), last=date(2027, 1, 17)):
    return local_occurrences(owner, first, last)


def dates(occurrences):
    return [occurrence.date for occurrence in occurrences]


def test_occasional_outing_appears_only_on_its_date(client, athlete, location):
    response = client.post(
        OCCASIONAL_URL, OUTING_DATA | {"location": location.pk}, format="json"
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["is_reschedulable"] is False
    assert client.get(OCCASIONAL_URL).json() == [payload]
    [outing] = agenda(athlete, date(2026, 1, 1), date(2028, 12, 31))
    assert outing.activity.pk == payload["id"]
    assert outing.date == date(2027, 1, 9)
    assert outing.start_time == time(9)
    assert outing.duration_s == 21600
    assert outing.location == location


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("date", None),
        ("date", "2027-02-30"),
        ("start_time", "09:00-03:00"),
        ("duration_s", 0),
        ("duration_s", 86401),
        ("time_zone", "Mars/Olympus"),
    ],
)
def test_rejects_invalid_occasional_activities(client, field, value):
    response = client.post(OCCASIONAL_URL, OUTING_DATA | {field: value}, format="json")

    assert response.status_code == 400
    assert set(response.json()) == {field}


def test_cancelling_an_occurrence_keeps_the_rule(client, athlete, rule):
    url = f"/api/schedule/recurring-activities/{rule.pk}"
    before = client.get(url).json()

    response = modify(client, rule)

    assert response.status_code == 201
    assert dates(agenda(athlete)) == [THURSDAY, NEXT_TUESDAY, NEXT_THURSDAY]
    assert client.get(url).json() == before

    modification_url = f"{MODIFICATIONS_URL}/{response.json()['id']}"
    assert client.delete(modification_url).status_code == 204
    assert dates(agenda(athlete)) == [TUESDAY, THURSDAY, NEXT_TUESDAY, NEXT_THURSDAY]


def test_usual_values_return_after_the_range(client, athlete, rule, location):
    response = modify(
        client,
        rule,
        action="change",
        ends_on="2027-01-12",
        start_time="07:00",
        duration_s=1800,
        location=location.pk,
    )

    assert response.status_code == 201
    changed, usual = (time(7), 1800, location), (time(18, 30), 5400, None)
    assert [
        (item.date, (item.start_time, item.duration_s, item.location))
        for item in agenda(athlete)
    ] == [
        (TUESDAY, changed),
        (THURSDAY, changed),
        (NEXT_TUESDAY, changed),
        (NEXT_THURSDAY, usual),
    ]


def test_a_trip_cancels_every_rule_but_keeps_occasional_activities(
    client, athlete, rule
):
    create_rule(athlete, weekdays=[3], type="strength")
    client.post(OCCASIONAL_URL, OUTING_DATA, format="json")

    response = modify(client, None, starts_on="2027-01-04", ends_on="2027-01-12")

    assert response.status_code == 201
    assert dates(agenda(athlete)) == [
        date(2027, 1, 9),
        date(2027, 1, 13),
        NEXT_THURSDAY,
    ]


def test_overlapping_modifications_are_resolved_predictably(client, athlete, rule):
    week = {"starts_on": "2027-01-04", "ends_on": "2027-01-10"}
    modify(client, rule, starts_on="2027-01-07", ends_on="2027-01-07")
    modify(client, rule, action="change", start_time="07:00", duration_s=1800, **week)
    modify(client, rule, action="change", start_time="08:00", **week)

    [changed] = agenda(athlete, last=date(2027, 1, 10))

    assert (changed.date, changed.start_time, changed.duration_s) == (
        TUESDAY,
        time(8),
        1800,
    )


def test_occurrences_respect_the_validity_of_the_rule_and_its_owner(athlete, other):
    create_rule(athlete, starts_on=THURSDAY, ends_on=NEXT_TUESDAY)
    create_rule(other)

    assert dates(agenda(athlete)) == [THURSDAY, NEXT_TUESDAY]


@pytest.mark.parametrize(
    ("changes", "errors"),
    [
        ({"ends_on": "2027-01-04"}, {"ends_on"}),
        ({"ends_on": None}, {"ends_on"}),
        ({"action": "unknown"}, {"action"}),
        ({"start_time": "07:00"}, {"start_time"}),
        ({"action": "change"}, {"non_field_errors"}),
        ({"action": "change", "duration_s": 0}, {"duration_s"}),
        (
            {"action": "change", "duration_s": 60, "recurring_activity": None},
            {"recurring_activity"},
        ),
        ({"starts_on": "2027-01-06", "ends_on": "2027-01-06"}, {"starts_on"}),
    ],
)
def test_rejects_invalid_modifications(client, rule, changes, errors):
    response = modify(client, rule, **changes)

    assert response.status_code == 400
    assert set(response.json()) == errors
    assert not TemporaryModification.objects.exists()


def test_partial_updates_are_validated_with_the_stored_values(client, athlete, rule):
    created = modify(client, rule).json()
    url = f"{MODIFICATIONS_URL}/{created['id']}"

    for invalid in ({"ends_on": "2027-01-01"}, {"action": "change"}, {"duration_s": 60}):
        assert client.patch(url, invalid, format="json").status_code == 400
    assert client.get(url).json() == created

    response = client.patch(url, {"ends_on": "2027-01-07"}, format="json")
    assert response.status_code == 200
    assert dates(agenda(athlete)) == [NEXT_TUESDAY, NEXT_THURSDAY]


def test_errors_are_shown_in_spanish(client, rule):
    response = modify(client, rule, starts_on="2027-01-06", ends_on="2027-01-06")

    assert response.json() == {
        "starts_on": ["La actividad no se realiza en esas fechas."]
    }


def test_rejects_another_athletes_activity_and_location(client, other, rule):
    foreign_location = Location.objects.create(
        owner=other, name="Sector privado", type=Location.Type.OUTDOOR
    )

    response = modify(client, create_rule(other))
    assert response.status_code == 400
    assert set(response.json()) == {"recurring_activity"}

    response = modify(client, rule, action="change", location=foreign_location.pk)
    assert response.status_code == 400
    assert set(response.json()) == {"location"}


def test_occasional_activities_are_isolated(athlete, other, assert_owner_isolation):
    own, foreign = (
        OccasionalActivity.objects.create(owner=owner, **OUTING_DATA)
        for owner in (athlete, other)
    )

    assert_owner_isolation(
        own=own,
        foreign=foreign,
        list_url=OCCASIONAL_URL,
        own_url=f"{OCCASIONAL_URL}/{own.pk}",
        foreign_url=f"{OCCASIONAL_URL}/{foreign.pk}",
        changes=OUTING_DATA,
    )


def test_modifications_are_isolated(athlete, other, assert_owner_isolation):
    changes = {"action": "cancel", "starts_on": "2027-01-05", "ends_on": "2027-01-05"}
    own, foreign = (
        TemporaryModification.objects.create(owner=owner, **changes)
        for owner in (athlete, other)
    )

    assert_owner_isolation(
        own=own,
        foreign=foreign,
        list_url=MODIFICATIONS_URL,
        own_url=f"{MODIFICATIONS_URL}/{own.pk}",
        foreign_url=f"{MODIFICATIONS_URL}/{foreign.pk}",
        changes=changes,
    )


def test_deleting_the_account_deletes_exceptions(client, rule, location):
    client.post(OCCASIONAL_URL, OUTING_DATA | {"location": location.pk}, format="json")
    modify(client, rule, action="change", location=location.pk)

    response = client.post(
        "/api/auth/delete-account", {"password": "Athlete passphrase 35!"}, format="json"
    )

    assert response.status_code == 204
    assert not OccasionalActivity.objects.exists()
    assert not TemporaryModification.objects.exists()
    assert not Location.objects.exists()
