import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError
from rest_framework.test import APIClient

from apps.scheduling.models import ScheduleConstraint


CONSTRAINTS_URL = "/api/schedule/constraints"
SUNDAY_REST = {"type": "rest_days", "severity": "hard", "parameters": {"weekdays": [7]}}
MAX_DURATION = {
    "type": "max_duration",
    "severity": "hard",
    "parameters": {"max_daily_s": 7200, "max_weekly_s": 28800},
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


def create_constraint(client, data, **changes):
    return client.post(CONSTRAINTS_URL, data | changes, format="json")


def constraint_url(constraint_id):
    return f"{CONSTRAINTS_URL}/{constraint_id}"


def test_lists_hard_sunday_rest_in_a_consumable_format(athlete, athlete_client):
    created = create_constraint(athlete_client, SUNDAY_REST)
    assert created.status_code == 201

    response = athlete_client.get(CONSTRAINTS_URL)

    assert response.status_code == 200
    [listed] = response.json()
    assert listed == created.json()
    assert listed["owner"] == athlete.pk
    assert {key: listed[key] for key in SUNDAY_REST} == SUNDAY_REST


@pytest.mark.parametrize("severity", ["hard", "soft"])
@pytest.mark.parametrize(
    ("constraint_type", "parameters", "stored"),
    [
        ("rest_days", {"weekdays": [7, 1, 7]}, {"weekdays": [1, 7]}),
        ("max_duration", {"max_daily_s": 3600}, {"max_daily_s": 3600}),
        ("max_duration", {"max_weekly_s": 604800}, {"max_weekly_s": 604800}),
        (
            "max_duration",
            {"max_daily_s": 3600, "max_weekly_s": 3600},
            {"max_daily_s": 3600, "max_weekly_s": 3600},
        ),
        (
            "time_window",
            {"start_time": "18:00", "end_time": "21:30"},
            {
                "weekdays": [1, 2, 3, 4, 5, 6, 7],
                "start_time": "18:00:00",
                "end_time": "21:30:00",
            },
        ),
        (
            "time_window",
            {"weekdays": [6], "start_time": "20:00", "end_time": "00:00"},
            {"weekdays": [6], "start_time": "20:00:00", "end_time": "00:00:00"},
        ),
    ],
)
def test_stores_normalized_parameters(
    athlete_client, severity, constraint_type, parameters, stored
):
    response = create_constraint(
        athlete_client,
        {"type": constraint_type, "severity": severity, "parameters": parameters},
    )

    assert response.status_code == 201
    assert response.json()["severity"] == severity
    assert response.json()["parameters"] == stored
    assert ScheduleConstraint.objects.get().parameters == stored


@pytest.mark.parametrize(
    ("constraint_type", "parameters", "field"),
    [
        ("rest_days", {}, "weekdays"),
        ("rest_days", {"weekdays": []}, "weekdays"),
        ("rest_days", {"weekdays": [0]}, "weekdays"),
        ("rest_days", {"weekdays": [8]}, "weekdays"),
        ("rest_days", {"weekdays": 7}, "weekdays"),
        ("rest_days", {"weekdays": [7], "max_daily_s": 60}, "max_daily_s"),
        ("rest_days", [7], "non_field_errors"),
        ("rest_days", "sunday", "non_field_errors"),
        ("max_duration", {}, "non_field_errors"),
        ("max_duration", {"max_daily_s": 0}, "max_daily_s"),
        ("max_duration", {"max_daily_s": 86401}, "max_daily_s"),
        ("max_duration", {"max_daily_s": None}, "max_daily_s"),
        ("max_duration", {"max_weekly_s": 604801}, "max_weekly_s"),
        ("max_duration", {"max_daily_s": 3601, "max_weekly_s": 3600}, "max_daily_s"),
        ("time_window", {"start_time": "18:00"}, "end_time"),
        ("time_window", {"start_time": "18:00", "end_time": "18:00"}, "end_time"),
        ("time_window", {"start_time": "18:00", "end_time": "09:00"}, "end_time"),
        (
            "time_window",
            {"start_time": "18:00-03:00", "end_time": "20:00"},
            "start_time",
        ),
    ],
)
def test_rejects_invalid_parameters(athlete_client, constraint_type, parameters, field):
    response = create_constraint(
        athlete_client,
        {"type": constraint_type, "severity": "hard", "parameters": parameters},
    )

    assert response.status_code == 400
    assert set(response.json()) == {"parameters"}
    assert set(response.json()["parameters"]) == {field}
    assert not ScheduleConstraint.objects.exists()


@pytest.mark.parametrize("field", ["type", "severity", "parameters"])
@pytest.mark.parametrize("value", [None, "unknown"])
def test_rejects_missing_or_unknown_values(athlete_client, field, value):
    data = {key: item for key, item in SUNDAY_REST.items() if key != field}

    for payload in (data, data | {field: value}):
        response = athlete_client.post(CONSTRAINTS_URL, payload, format="json")
        assert response.status_code == 400
        assert set(response.json()) == {field}
    assert not ScheduleConstraint.objects.exists()


def test_incoherent_maximums_are_explained_in_spanish(athlete_client):
    created = create_constraint(athlete_client, MAX_DURATION).json()
    url = constraint_url(created["id"])

    response = athlete_client.patch(
        url,
        {"parameters": {"max_daily_s": 7200, "max_weekly_s": 3600}},
        format="json",
    )

    assert response.status_code == 400
    assert response.json() == {
        "parameters": {
            "max_daily_s": ["El máximo diario no puede ser mayor que el máximo semanal."]
        }
    }
    assert athlete_client.get(url).json() == created


def test_maximums_cannot_be_split_across_constraints(athlete, athlete_client):
    hard = create_constraint(athlete_client, MAX_DURATION).json()
    duplicate = create_constraint(
        athlete_client, MAX_DURATION, parameters={"max_weekly_s": 3600}
    )
    assert duplicate.status_code == 400
    assert set(duplicate.json()) == {"type"}

    soft = create_constraint(athlete_client, MAX_DURATION, severity="soft")
    assert soft.status_code == 201
    response = athlete_client.patch(
        constraint_url(soft.json()["id"]), {"severity": "hard"}, format="json"
    )
    assert response.status_code == 400
    assert set(response.json()) == {"type"}

    response = athlete_client.put(
        constraint_url(hard["id"]), MAX_DURATION, format="json"
    )
    assert response.status_code == 200
    with pytest.raises(IntegrityError):
        ScheduleConstraint.objects.create(owner=athlete, **MAX_DURATION)


def test_edits_and_deletes_a_constraint(athlete_client):
    url = constraint_url(create_constraint(athlete_client, SUNDAY_REST).json()["id"])

    response = athlete_client.patch(url, {"severity": "soft"}, format="json")
    assert response.status_code == 200
    assert response.json()["severity"] == "soft"
    assert response.json()["parameters"] == {"weekdays": [7]}

    # The stored parameters do not fit the new type.
    response = athlete_client.patch(url, {"type": "max_duration"}, format="json")
    assert response.status_code == 400
    assert set(response.json()) == {"parameters"}

    assert athlete_client.put(url, MAX_DURATION, format="json").status_code == 200
    assert athlete_client.delete(url).status_code == 204
    assert not ScheduleConstraint.objects.exists()


def test_constraints_are_isolated_between_users(athlete, assert_owner_isolation):
    other = get_user_model().objects.create_user(
        username="other", password="Athlete passphrase 35!"
    )
    own = ScheduleConstraint.objects.create(owner=athlete, **MAX_DURATION)
    foreign = ScheduleConstraint.objects.create(owner=other, **MAX_DURATION)

    assert_owner_isolation(
        own=own,
        foreign=foreign,
        list_url=CONSTRAINTS_URL,
        own_url=constraint_url(own.pk),
        foreign_url=constraint_url(foreign.pk),
        changes=MAX_DURATION,
    )
