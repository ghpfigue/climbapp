from datetime import date
from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model

from apps.profile.models import AthleteProfile, BodyMeasurement


PROFILE_URL = "/api/profile"
MEASUREMENTS_URL = "/api/profile/measurements"

pytestmark = pytest.mark.django_db


@pytest.fixture
def athlete(client):
    user = get_user_model().objects.create_user(username="athlete")
    client.force_login(user)
    return user


def post_measurement(client, measured_on, weight_kg, provenance="measured"):
    return client.post(
        MEASUREMENTS_URL,
        {
            "measured_on": measured_on,
            "weight_kg": weight_kg,
            "provenance": provenance,
        },
        content_type="application/json",
    )


def test_appends_weight_measurements_without_overwriting_previous_values(
    client, athlete
):
    first = post_measurement(client, "2024-01-15", "64.50", "measured")
    second = post_measurement(client, "2024-01-15", "65.25", "self_reported")

    assert first.status_code == 201
    assert second.status_code == 201
    assert first.json()["id"] != second.json()["id"]
    assert {
        key: second.json()[key]
        for key in ("measured_on", "weight_kg", "provenance")
    } == {
        "measured_on": "2024-01-15",
        "weight_kg": "65.25",
        "provenance": "self_reported",
    }
    assert list(
        BodyMeasurement.objects.filter(profile__user=athlete).values_list(
            "measured_on", "weight_kg", "provenance"
        )
    ) == [
        (date(2024, 1, 15), Decimal("64.50"), "measured"),
        (date(2024, 1, 15), Decimal("65.25"), "self_reported"),
    ]


def test_lists_measurements_chronologically_within_an_inclusive_date_range(
    client, athlete
):
    profile = AthleteProfile.objects.create(user=athlete)
    for measured_on, weight_kg in [
        (date(2024, 3, 10), "63.00"),
        (date(2024, 1, 15), "65.00"),
        (date(2024, 2, 20), "64.00"),
        (date(2024, 5, 1), "62.00"),
    ]:
        BodyMeasurement.objects.create(
            profile=profile,
            measured_on=measured_on,
            weight_kg=weight_kg,
            provenance="measured",
        )
    other = get_user_model().objects.create_user(username="other")
    BodyMeasurement.objects.create(
        profile=AthleteProfile.objects.create(user=other),
        measured_on=date(2024, 2, 21),
        weight_kg="80.00",
        provenance="measured",
    )

    response = client.get(
        MEASUREMENTS_URL, {"date_from": "2024-02-20", "date_to": "2024-05-01"}
    )

    assert response.status_code == 200
    assert [
        (item["measured_on"], item["weight_kg"]) for item in response.json()
    ] == [
        ("2024-02-20", "64.00"),
        ("2024-03-10", "63.00"),
        ("2024-05-01", "62.00"),
    ]


def test_current_weight_comes_from_the_most_recent_measurement(client, athlete):
    assert post_measurement(client, "2024-03-10", "63.50").status_code == 201
    assert post_measurement(client, "2024-01-15", "70.00").status_code == 201

    profile = AthleteProfile.objects.get(user=athlete)
    assert profile.weight_kg == Decimal("63.50")
    assert client.get(PROFILE_URL).json()["weight_kg"] == "63.50"

    assert post_measurement(client, "2024-03-10", "64.00").status_code == 201
    profile.refresh_from_db()
    assert profile.weight_kg == Decimal("64.00")
    assert client.get(PROFILE_URL).json()["weight_kg"] == "64.00"


def test_rejects_a_reversed_date_range(client, athlete):
    response = client.get(
        MEASUREMENTS_URL, {"date_from": "2024-05-02", "date_to": "2024-05-01"}
    )

    assert response.status_code == 400
    assert set(response.json()) == {"date_to"}
