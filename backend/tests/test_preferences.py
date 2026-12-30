import pytest
from django.contrib.auth import get_user_model
from django.http import HttpResponse
from django.test import Client, RequestFactory
from django.utils import timezone, translation

from apps.profile.middleware import ProfilePreferencesMiddleware
from apps.profile.models import AthleteProfile


PREFERENCES_URL = "/api/profile/preferences"
DEFAULT_PREFERENCES = {
    "language": "es",
    "time_zone": "America/Argentina/Cordoba",
    "unit_system": "metric",
    "boulder_grade_system": "fontainebleau",
    "sport_grade_system": "french",
}

pytestmark = pytest.mark.django_db


@pytest.fixture
def athlete():
    return get_user_model().objects.create_user(
        username="athlete", password="Athlete passphrase 35!"
    )


@pytest.fixture
def athlete_client(client, athlete):
    client.force_login(athlete)
    return client


def update_preferences(client, **preferences):
    return client.patch(PREFERENCES_URL, preferences, content_type="application/json")


def test_new_athlete_has_default_preferences(athlete_client):
    response = athlete_client.get(PREFERENCES_URL)

    assert response.status_code == 200
    assert response.json() == DEFAULT_PREFERENCES


def test_rejects_invalid_time_zone_without_saving_it(athlete, athlete_client):
    athlete_client.get(PREFERENCES_URL)

    response = update_preferences(athlete_client, time_zone="Invalid/Time_Zone")

    assert response.status_code == 400
    assert response.json() == {"time_zone": ["Ingresá una zona horaria IANA válida."]}
    athlete.athlete_profile.refresh_from_db()
    assert athlete.athlete_profile.time_zone == DEFAULT_PREFERENCES["time_zone"]


def test_athlete_can_update_all_preferences(athlete_client):
    expected = {
        "language": "en",
        "time_zone": "Europe/Madrid",
        "unit_system": "imperial",
        "boulder_grade_system": "v_scale",
        "sport_grade_system": "uiaa",
    }

    response = update_preferences(athlete_client, **expected)

    assert response.status_code == 200
    assert response.json() == expected
    assert athlete_client.get(PREFERENCES_URL).json() == expected


def test_configured_english_language_is_used_for_api_errors(athlete_client):
    response = update_preferences(athlete_client, language="en")
    assert response.status_code == 200

    invalid_zone = update_preferences(athlete_client, time_zone="Invalid/Time_Zone")
    invalid_units = update_preferences(athlete_client, unit_system="unknown")
    not_allowed = athlete_client.put(PREFERENCES_URL, {}, content_type="application/json")

    assert invalid_zone.status_code == 400
    assert invalid_zone.json() == {"time_zone": ["Enter a valid IANA time zone."]}
    assert invalid_units.status_code == 400
    assert "not a valid choice" in invalid_units.json()["unit_system"][0]
    assert not_allowed.status_code == 405
    assert not_allowed.json() == {"detail": 'Method "PUT" not allowed.'}


def test_anonymous_access_returns_401_in_spanish(client):
    response = client.get(PREFERENCES_URL)

    with translation.override("es"):
        expected_detail = translation.gettext(
            "Authentication credentials were not provided."
        )

    assert response.status_code == 401
    assert response.json() == {"detail": expected_detail}
    assert expected_detail != "Authentication credentials were not provided."


def test_preferences_are_isolated_between_users(athlete_client):
    response = update_preferences(athlete_client, unit_system="imperial")
    assert response.status_code == 200

    other = get_user_model().objects.create_user(
        username="other", password="Athlete passphrase 35!"
    )
    other_client = Client()
    other_client.force_login(other)

    assert other_client.get(PREFERENCES_URL).json() == DEFAULT_PREFERENCES
    assert update_preferences(other_client, language="en").status_code == 200
    athlete_preferences = athlete_client.get(PREFERENCES_URL).json()
    assert athlete_preferences["language"] == "es"
    assert athlete_preferences["unit_system"] == "imperial"


def test_middleware_activates_and_restores_time_zone(athlete):
    AthleteProfile.objects.create(user=athlete, time_zone="Europe/Madrid")
    request = RequestFactory().get(PREFERENCES_URL)
    request.user = athlete
    active_zones = []

    def get_response(_request):
        active_zones.append(timezone.get_current_timezone_name())
        return HttpResponse()

    with timezone.override("UTC"):
        response = ProfilePreferencesMiddleware(get_response)(request)

        assert response.status_code == 200
        assert active_zones == ["Europe/Madrid"]
        assert timezone.get_current_timezone_name() == "UTC"


def test_athlete_without_profile_uses_the_zone_shown_in_preferences(athlete, athlete_client):
    request = RequestFactory().get("/")
    request.user = athlete
    active_zones = []

    def get_response(_request):
        active_zones.append(timezone.get_current_timezone_name())
        return HttpResponse()

    ProfilePreferencesMiddleware(get_response)(request)

    assert not AthleteProfile.objects.filter(user=athlete).exists()
    assert active_zones == ["America/Argentina/Cordoba"]
    assert athlete_client.get(PREFERENCES_URL).json()["time_zone"] == active_zones[0]


@pytest.mark.parametrize(
    "field", ["language", "boulder_grade_system", "sport_grade_system"]
)
def test_rejects_invalid_preference_choices(athlete_client, field):
    response = update_preferences(athlete_client, **{field: "unknown"})

    assert response.status_code == 400
    assert set(response.json()) == {field}
