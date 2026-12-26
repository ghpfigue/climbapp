import pytest
from django.contrib.auth import get_user_model
from django.test import Client

from apps.exercises.models import Exercise
from apps.profile.models import ExercisePreference


PREFERENCES_URL = "/api/profile/exercise-preferences"
EXERCISES_URL = "/api/exercises"

pytestmark = pytest.mark.django_db


@pytest.fixture
def athlete(client):
    user = get_user_model().objects.create_user(username="athlete")
    client.force_login(user)
    return user


def make_exercise(name, *patterns):
    return Exercise.objects.create(
        name_es=name,
        description_es=f"Descripción de {name}.",
        objectives=["Entrenar."],
        primary_capacities=[Exercise.Capacity.STRENGTH],
        movement_patterns=list(patterns or (Exercise.MovementPattern.PULL,)),
        minimum_experience=Exercise.Experience.BEGINNER,
        intensity=Exercise.Intensity.MODERATE,
    )


def create_preference(client, **data):
    return client.post(PREFERENCES_URL, data, content_type="application/json")


def test_excluded_exercise_is_listed_as_a_hard_constraint(client, athlete):
    exercise = make_exercise("Dominadas")

    response = create_preference(
        client,
        exercise_id=exercise.pk,
        preference_type=ExercisePreference.PreferenceType.EXCLUDED,
    )

    assert response.status_code == 201
    preference = ExercisePreference.objects.get(owner=athlete)
    assert preference.exercise == exercise
    assert preference.movement_pattern is None
    assert response.json()["id"] == preference.pk
    assert response.json()["exercise_id"] == exercise.pk
    assert response.json()["movement_pattern"] is None
    assert response.json()["preference_type"] == "excluded"
    assert response.json()["constraint_type"] == "hard"
    assert client.get(PREFERENCES_URL).json() == [response.json()]


def test_preferred_movement_pattern_is_listed_as_a_soft_constraint(client, athlete):
    response = create_preference(
        client,
        movement_pattern=Exercise.MovementPattern.HANG,
        preference_type=ExercisePreference.PreferenceType.PREFERRED,
    )

    assert response.status_code == 201
    preference = ExercisePreference.objects.get(owner=athlete)
    assert preference.exercise is None
    assert preference.movement_pattern == Exercise.MovementPattern.HANG
    assert response.json()["exercise_id"] is None
    assert response.json()["movement_pattern"] == "hang"
    assert response.json()["preference_type"] == "preferred"
    assert response.json()["constraint_type"] == "soft"
    assert client.get(PREFERENCES_URL).json() == [response.json()]


def test_candidates_indicate_exclusions_by_exercise_and_pattern(client, athlete):
    excluded = make_exercise("Dominadas")
    make_exercise("Flexiones", Exercise.MovementPattern.PUSH)
    available = make_exercise("Sentadilla", Exercise.MovementPattern.SQUAT)
    ExercisePreference.objects.create(
        owner=athlete,
        exercise=excluded,
        preference_type=ExercisePreference.PreferenceType.EXCLUDED,
    )
    ExercisePreference.objects.create(
        owner=athlete,
        movement_pattern=Exercise.MovementPattern.PUSH,
        preference_type=ExercisePreference.PreferenceType.EXCLUDED,
    )
    other = get_user_model().objects.create_user(username="other")
    ExercisePreference.objects.create(
        owner=other,
        exercise=available,
        preference_type=ExercisePreference.PreferenceType.EXCLUDED,
    )

    response = client.get(EXERCISES_URL)

    assert response.status_code == 200
    exclusions = {item["name"]: item["is_excluded"] for item in response.json()}
    assert exclusions == {
        "Dominadas": True,
        "Flexiones": True,
        "Sentadilla": False,
    }


def test_preference_can_change_and_be_removed(client, athlete):
    exercise = make_exercise("Dominadas")
    preference = ExercisePreference.objects.create(
        owner=athlete,
        exercise=exercise,
        preference_type=ExercisePreference.PreferenceType.PREFERRED,
    )
    url = f"{PREFERENCES_URL}/{preference.pk}"

    response = client.patch(
        url,
        {"preference_type": ExercisePreference.PreferenceType.EXCLUDED},
        content_type="application/json",
    )

    assert response.status_code == 200
    assert response.json()["preference_type"] == "excluded"
    assert response.json()["constraint_type"] == "hard"
    assert client.get(EXERCISES_URL).json()[0]["is_excluded"] is True

    assert client.delete(url).status_code == 204
    assert client.get(PREFERENCES_URL).json() == []
    assert client.get(EXERCISES_URL).json()[0]["is_excluded"] is False


def test_requires_exactly_one_valid_library_target(client, athlete):
    exercise = make_exercise("Dominadas")

    missing = create_preference(
        client, preference_type=ExercisePreference.PreferenceType.PREFERRED
    )
    both = create_preference(
        client,
        exercise_id=exercise.pk,
        movement_pattern=Exercise.MovementPattern.PULL,
        preference_type=ExercisePreference.PreferenceType.EXCLUDED,
    )
    unknown = create_preference(
        client,
        exercise_id=exercise.pk + 1,
        preference_type=ExercisePreference.PreferenceType.EXCLUDED,
    )

    assert missing.status_code == 400
    assert set(missing.json()) == {"non_field_errors"}
    assert both.status_code == 400
    assert set(both.json()) == {"non_field_errors"}
    assert unknown.status_code == 400
    assert set(unknown.json()) == {"exercise_id"}
    assert not ExercisePreference.objects.filter(owner=athlete).exists()


def test_rejects_a_duplicate_preference_for_the_same_target(client, athlete):
    exercise = make_exercise("Dominadas")
    ExercisePreference.objects.create(
        owner=athlete,
        exercise=exercise,
        preference_type=ExercisePreference.PreferenceType.PREFERRED,
    )

    response = create_preference(
        client,
        exercise_id=exercise.pk,
        preference_type=ExercisePreference.PreferenceType.EXCLUDED,
    )

    assert response.status_code == 400
    assert set(response.json()) == {"non_field_errors"}
    preference = ExercisePreference.objects.get(owner=athlete)
    assert preference.preference_type == ExercisePreference.PreferenceType.PREFERRED


def test_preference_details_are_scoped_to_the_authenticated_owner(client, athlete):
    other = get_user_model().objects.create_user(username="other")
    exercise = make_exercise("Dominadas")
    preference = ExercisePreference.objects.create(
        owner=other,
        exercise=exercise,
        preference_type=ExercisePreference.PreferenceType.EXCLUDED,
    )

    response = client.get(f"{PREFERENCES_URL}/{preference.pk}")

    assert response.status_code == 404
    assert client.get(PREFERENCES_URL).json() == []
    assert preference.preference_type == ExercisePreference.PreferenceType.EXCLUDED


def test_exercise_preferences_require_authentication():
    anonymous = Client()

    assert anonymous.get(PREFERENCES_URL).status_code == 401
    assert (
        create_preference(
            anonymous,
            movement_pattern=Exercise.MovementPattern.PULL,
            preference_type=ExercisePreference.PreferenceType.PREFERRED,
        ).status_code
        == 401
    )
