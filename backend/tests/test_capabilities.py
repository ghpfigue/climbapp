from datetime import UTC, datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.utils import timezone
from django.utils.dateparse import parse_datetime

from apps.profile.models import AthleteProfile, CapabilityMeasurement
from shared_kernel.measurements import Unit


PROFILE_URL = "/api/profile/capabilities"
MEASUREMENTS_URL = "/api/profile/capabilities/measurements"
DIMENSIONS = list(CapabilityMeasurement.Dimension.values)
RECORD_FIELDS = {
    "id",
    "dimension",
    "metric",
    "value",
    "unit",
    "provenance",
    "date",
    "confidence",
    "created_at",
}
ENTRY_FIELDS = {"dimension", "status", "current"}

pytestmark = pytest.mark.django_db


@pytest.fixture
def athlete(client):
    user = get_user_model().objects.create_user(username="athlete")
    client.force_login(user)
    return user


def today():
    """Current date for an athlete who has not chosen a time zone."""
    return timezone.localdate(timezone=ZoneInfo("America/Argentina/Cordoba"))


def payload(**changes):
    return {
        "dimension": "finger_strength",
        "metric": "max_hang_added_weight",
        "value": "20.000",
        "unit": "kg",
        "provenance": "measured",
        "date": today().isoformat(),
        "confidence": "high",
    } | changes


def record(client, data, **kwargs):
    return client.post(MEASUREMENTS_URL, data, content_type="application/json", **kwargs)


def create_measurement(
    user, provenance, days_ago, *, dimension="pull", value="1", **overrides
):
    fields = {
        "user": user,
        "dimension": dimension,
        "metric": "max_hang_time",
        "value": Decimal(value),
        "unit": "s",
        "date": today() - timedelta(days=days_ago),
        "provenance": provenance,
        "confidence": "medium",
    }
    return CapabilityMeasurement.objects.create(**(fields | overrides))


def profile(client):
    response = client.get(PROFILE_URL)
    assert response.status_code == 200
    return {entry["dimension"]: entry for entry in response.json()}


def test_records_value_with_metric_unit_provenance_date_and_confidence(
    client, athlete
):
    data = payload()

    response = record(client, data)

    assert response.status_code == 201
    body = response.json()
    assert set(body) == RECORD_FIELDS
    assert {key: body[key] for key in data} == data
    measurement = CapabilityMeasurement.objects.get(user=athlete)
    assert measurement.pk == body["id"]
    assert parse_datetime(body["created_at"]) == measurement.created_at
    assert measurement.dimension == CapabilityMeasurement.Dimension.FINGER_STRENGTH
    assert measurement.metric == "max_hang_added_weight"
    assert (measurement.value, measurement.unit) == (Decimal("20.000"), "kg")
    assert measurement.date == today()
    assert measurement.provenance == "measured"
    assert measurement.confidence == "high"
    assert client.get(MEASUREMENTS_URL).json() == [body]


@pytest.mark.parametrize(
    ("value", "unit", "stored_value", "stored_unit"),
    [
        ("150.125", "lb", "68.096", "kg"),
        ("2.5", "min", "150.000", "s"),
        ("30.5", "s", "30.500", "s"),
        ("12", "reps", "12.000", "reps"),
        ("0", "kg", "0.000", "kg"),
        ("4", "points", "4.000", "points"),
        ("9.81", "N", "9.810", "N"),
        ("0.45", "m", "0.450", "m"),
        ("45", "°", "45.000", "°"),
    ],
)
def test_stores_the_amount_in_the_canonical_unit(
    client, athlete, value, unit, stored_value, stored_unit
):
    response = record(client, payload(value=value, unit=unit))

    assert response.status_code == 201
    assert (response.json()["value"], response.json()["unit"]) == (
        stored_value,
        stored_unit,
    )
    measurement = CapabilityMeasurement.objects.get(user=athlete)
    assert (measurement.value, measurement.unit) == (Decimal(stored_value), stored_unit)


def test_capability_units_are_supported_by_the_shared_kernel():
    assert set(CapabilityMeasurement.Unit) <= set(Unit)
    assert set(CapabilityMeasurement.Unit.values) == {
        "kg",
        "lb",
        "s",
        "min",
        "m",
        "N",
        "°",
        "reps",
        "points",
    }


def test_every_dimension_without_records_is_explicitly_unknown(client, athlete):
    unknown = [
        {"dimension": dimension, "status": "unknown", "current": None}
        for dimension in DIMENSIONS
    ]

    response = client.get(PROFILE_URL)

    assert response.status_code == 200
    assert response.json() == unknown
    assert not AthleteProfile.objects.filter(user=athlete).exists()

    recorded = record(client, payload())
    assert recorded.status_code == 201

    assert client.get(PROFILE_URL).json() == [
        {"dimension": "finger_strength", "status": "known", "current": recorded.json()},
        *unknown[1:],
    ]


@pytest.mark.parametrize(
    ("records", "expected_value"),
    [
        ([("measured", 30, "1"), ("self_reported", 1, "2"), ("estimated", 0, "3")], "1"),
        ([("measured", 30, "1"), ("imported", 1, "2"), ("calculated", 1, "3")], "1"),
        ([("unknown", 0, "1"), ("measured", 30, "2")], "2"),
        ([("measured", 30, "1"), ("ai_inferred", 0, "2")], "1"),
        ([("measured", 30, "1"), ("measured", 5, "2")], "2"),
        ([("measured", 30, "1"), ("measured", 30, "2")], "2"),
        (
            [("estimated", 0, "1"), ("self_reported", 20, "2"), ("unknown", 10, "3")],
            "2",
        ),
        ([("self_reported", 20, "1"), ("imported", 5, "2"), ("calculated", 10, "3")], "2"),
        ([("estimated", 20, "1"), ("ai_inferred", 5, "2"), ("unknown", 10, "3")], "2"),
        ([("estimated", 10, "1"), ("unknown", 10, "2"), ("self_reported", 3, "3")], "3"),
    ],
)
def test_current_value_follows_the_documented_rule(
    client, athlete, records, expected_value
):
    for provenance, days_ago, value in records:
        create_measurement(athlete, provenance, days_ago, value=value)

    current = profile(client)["pull"]["current"]

    assert Decimal(current["value"]) == Decimal(expected_value)


def test_measured_record_is_current_over_newer_self_reported_or_estimated(
    client, athlete
):
    measured = create_measurement(athlete, "measured", 30, value="40")
    create_measurement(athlete, "self_reported", 7, value="50", metric="perceived_effort")
    create_measurement(athlete, "estimated", 0, value="60")

    assert profile(client)["pull"]["current"]["id"] == measured.pk

    newer_measured = create_measurement(athlete, "measured", 1, value="45")
    assert profile(client)["pull"]["current"]["id"] == newer_measured.pk


def test_profile_has_no_global_fitness_classification(client, athlete):
    for dimension in DIMENSIONS[:3]:
        create_measurement(athlete, "measured", 0, dimension=dimension)

    response = client.get(PROFILE_URL)

    assert response.status_code == 200
    assert [entry["dimension"] for entry in response.json()] == DIMENSIONS
    assert all(set(entry) == ENTRY_FIELDS for entry in response.json())
    assert all(
        set(entry["current"]) == RECORD_FIELDS
        for entry in response.json()
        if entry["current"] is not None
    )


@pytest.mark.parametrize(
    ("changes", "field"),
    [
        ({"dimension": "strength"}, "dimension"),
        ({"metric": "Max Hang"}, "metric"),
        ({"metric": ""}, "metric"),
        ({"value": "-1"}, "value"),
        ({"value": "NaN"}, "value"),
        ({"value": 1.5, "unit": "reps"}, "value"),
        ({"value": "16666.667", "unit": "min"}, "value"),
        ({"unit": "kcal"}, "unit"),
        ({"unit": "stone"}, "unit"),
        ({"date": (today() + timedelta(days=1)).isoformat()}, "date"),
        ({"provenance": "guessed"}, "provenance"),
        ({"confidence": "sure"}, "confidence"),
    ],
)
def test_rejects_invalid_measurements_without_saving_any_changes(
    client, athlete, changes, field
):
    response = record(client, payload(**changes))

    assert response.status_code == 400
    assert set(response.json()) == {field}
    assert not CapabilityMeasurement.objects.filter(user=athlete).exists()


def test_missing_fields_are_rejected(client, athlete):
    for field in RECORD_FIELDS - {"id", "created_at"}:
        data = payload()
        del data[field]

        response = record(client, data)

        assert response.status_code == 400
        assert set(response.json()) == {field}
    assert not CapabilityMeasurement.objects.filter(user=athlete).exists()


def test_uses_spanish_for_custom_validation_messages(client, athlete):
    invalid_metric = record(client, payload(metric="Max Hang"))
    fractional_repetitions = record(client, payload(value=1.5, unit="reps"))

    assert invalid_metric.status_code == fractional_repetitions.status_code == 400
    assert invalid_metric.json() == {"metric": ["Ingresá un código de métrica válido."]}
    assert fractional_repetitions.json() == {
        "value": ["Ingresá un número entero de repeticiones."]
    }


def test_accepts_the_athlete_local_date(client, athlete):
    zone = "Pacific/Kiritimati" if timezone.now().hour >= 12 else "Etc/GMT+12"
    AthleteProfile.objects.create(user=athlete, time_zone=zone)
    local_date = timezone.localtime(timezone.now(), ZoneInfo(zone)).date()
    assert local_date != timezone.localdate()

    response = record(client, payload(date=local_date.isoformat()))

    assert response.status_code == 201
    assert CapabilityMeasurement.objects.get(user=athlete).date == local_date


def test_uses_the_cordoba_date_for_athletes_without_profile(client, athlete, monkeypatch):
    monday_at_22_in_cordoba = datetime(2026, 3, 3, 1, tzinfo=UTC)
    monkeypatch.setattr("django.utils.timezone.now", lambda: monday_at_22_in_cordoba)

    monday = record(client, payload(date="2026-03-02"))
    tuesday = record(client, payload(date="2026-03-03"))

    assert not AthleteProfile.objects.filter(user=athlete).exists()
    assert monday.status_code == 201
    assert tuesday.status_code == 400
    assert set(tuesday.json()) == {"date"}


def test_history_lists_own_records_chronologically_with_date_filters(
    client, athlete
):
    oldest = create_measurement(athlete, "measured", 10)
    newest = create_measurement(athlete, "measured", 1)
    middle = create_measurement(athlete, "self_reported", 10, dimension="push")
    other = get_user_model().objects.create_user(username="other")
    create_measurement(other, "measured", 0, dimension="push")
    query = f"?date_from={oldest.date.isoformat()}&date_to={middle.date.isoformat()}"

    response = client.get(f"{MEASUREMENTS_URL}{query}")

    assert response.status_code == 200
    assert [item["id"] for item in response.json()] == [oldest.pk, middle.pk]
    assert [item["id"] for item in client.get(MEASUREMENTS_URL).json()] == [
        oldest.pk,
        middle.pk,
        newest.pk,
    ]
    push_history = client.get(f"{MEASUREMENTS_URL}?dimension=push").json()
    assert [item["id"] for item in push_history] == [middle.pk]
    assert client.get(f"{MEASUREMENTS_URL}?dimension=strength").status_code == 400


def test_records_are_isolated_between_athletes(client, athlete):
    other = get_user_model().objects.create_user(username="other")
    create_measurement(other, "measured", 0)

    assert client.get(MEASUREMENTS_URL).json() == []
    assert profile(client) == {
        dimension: {"dimension": dimension, "status": "unknown", "current": None}
        for dimension in DIMENSIONS
    }

    response = record(client, payload(user=other.pk))

    assert response.status_code == 201
    own = CapabilityMeasurement.objects.get(user=athlete)
    assert own.dimension == "finger_strength"
    assert CapabilityMeasurement.objects.filter(user=other).count() == 1


def test_capabilities_require_authentication_and_csrf(client, athlete):
    anonymous = Client()
    assert anonymous.get(PROFILE_URL).status_code == 401
    assert anonymous.get(MEASUREMENTS_URL).status_code == 401
    assert record(anonymous, payload()).status_code == 401

    csrf_client = Client(enforce_csrf_checks=True)
    csrf_client.force_login(athlete)
    assert record(csrf_client, payload()).status_code == 403
    csrf_client.get("/api/auth/csrf")
    token = csrf_client.cookies["csrftoken"].value
    assert (
        record(csrf_client, payload(), headers={"X-CSRFToken": token}).status_code
        == 201
    )
