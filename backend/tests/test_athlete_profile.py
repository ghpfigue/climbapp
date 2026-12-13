from datetime import date, timedelta
from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from django.test import Client
from django.utils import timezone

from apps.profile.models import AthleteProfile


PROFILE_URL = "/api/profile"
PREFERENCES_URL = "/api/profile/preferences"
PROFILE_DATA = {
    "display_name": "Ada",
    "birth_date": "1990-05-16",
    "height_m": "1.725",
    "weight_kg": "64.50",
    "training_years": "3.5",
    "weekly_training_sessions": 4,
    "weekly_training_duration_s": 10800,
    "weekly_training_intensity": "moderate",
}

pytestmark = pytest.mark.django_db


@pytest.fixture
def athlete(client):
    user = get_user_model().objects.create_user(username="athlete")
    client.force_login(user)
    return user


def patch_profile(client, data, **kwargs):
    return client.patch(PROFILE_URL, data, content_type="application/json", **kwargs)


def test_creates_profile_in_canonical_units(client, athlete):
    response = patch_profile(client, PROFILE_DATA)

    assert response.status_code == 200
    assert response.json() == PROFILE_DATA
    profile = AthleteProfile.objects.get(user=athlete)
    assert profile.display_name == "Ada"
    assert profile.birth_date == date(1990, 5, 16)
    assert profile.height_m == Decimal("1.725")
    assert profile.weight_kg == Decimal("64.50")
    assert profile.training_years == Decimal("3.5")
    assert profile.weekly_training_sessions == 4
    assert profile.weekly_training_duration_s == 10800
    assert (
        profile.weekly_training_intensity == AthleteProfile.TrainingIntensity.MODERATE
    )
    assert client.get(PROFILE_URL).json() == PROFILE_DATA


def test_unreported_fields_are_null_for_new_and_existing_profiles(client, athlete):
    empty_profile = dict.fromkeys(PROFILE_DATA)
    response = client.get(PROFILE_URL)
    assert response.status_code == 200
    assert response.json() == empty_profile
    assert not AthleteProfile.objects.filter(user=athlete).exists()

    AthleteProfile.objects.create(user=athlete, unit_system="imperial")
    assert client.get(PROFILE_URL).json() == empty_profile

    response = patch_profile(
        client, {"height_m": "1.800", "weekly_training_sessions": 0}
    )
    assert response.status_code == 200
    assert response.json() == (
        empty_profile | {"height_m": "1.800", "weekly_training_sessions": 0}
    )
    assert client.get(PREFERENCES_URL).json()["unit_system"] == "imperial"

    assert (
        client.patch(
            PREFERENCES_URL, {"language": "en"}, content_type="application/json"
        ).status_code
        == 200
    )
    response = patch_profile(client, {"height_m": None})
    assert response.status_code == 200
    assert response.json() == (empty_profile | {"weekly_training_sessions": 0})


def test_rejects_invalid_measurements_without_saving_any_changes(client, athlete):
    AthleteProfile.objects.create(user=athlete, display_name="Ada")

    response = patch_profile(
        client,
        {
            "display_name": "Changed",
            "weight_kg": "0",
            "height_m": "4.000",
            "training_years": "-1",
            "weekly_training_sessions": -1,
            "weekly_training_duration_s": 604801,
            "weekly_training_intensity": "unknown",
            "birth_date": (timezone.localdate() + timedelta(days=2)).isoformat(),
        },
    )

    assert response.status_code == 400
    assert set(response.json()) == set(PROFILE_DATA) - {"display_name"}
    assert client.get(PROFILE_URL).json() == (
        dict.fromkeys(PROFILE_DATA) | {"display_name": "Ada"}
    )


def test_profile_is_scoped_to_the_authenticated_user(client, athlete):
    other = get_user_model().objects.create_user(username="other")
    AthleteProfile.objects.create(user=other, display_name="Other athlete")

    assert client.get(PROFILE_URL).json()["display_name"] is None
    response = patch_profile(client, {"display_name": "Ada", "user": other.pk})
    assert response.status_code == 200
    assert AthleteProfile.objects.get(user=athlete).display_name == "Ada"
    assert AthleteProfile.objects.get(user=other).display_name == "Other athlete"


def test_profile_requires_authentication_and_csrf(client, athlete):
    anonymous = Client()
    assert anonymous.get(PROFILE_URL).status_code == 401
    assert patch_profile(anonymous, PROFILE_DATA).status_code == 401

    csrf_client = Client(enforce_csrf_checks=True)
    csrf_client.force_login(athlete)
    assert patch_profile(csrf_client, PROFILE_DATA).status_code == 403
    csrf_client.get("/api/auth/csrf")
    token = csrf_client.cookies["csrftoken"].value
    assert (
        patch_profile(
            csrf_client, PROFILE_DATA, headers={"X-CSRFToken": token}
        ).status_code
        == 200
    )
