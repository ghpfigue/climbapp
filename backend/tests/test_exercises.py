import pytest
from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction

from apps.exercises.models import Exercise, ExerciseParameter, ExercisePrecaution
from apps.profile.models import AthleteProfile


pytestmark = pytest.mark.django_db
LIST_URL = "/api/exercises"


@pytest.fixture
def athlete(client):
    user = get_user_model().objects.create_user(username="athlete")
    client.force_login(user)
    return user


@pytest.fixture
def exercise():
    exercise = Exercise(
        name_es="Suspensión",
        name_en="Dead hang",
        description_es="Colgarse de una barra.",
        cues_es=["Mantené el cuerpo estable."],
        cues_en=["Keep your body steady."],
        objectives=["Entrenar la fuerza de agarre."],
        primary_capacities=[Exercise.Capacity.FINGER_STRENGTH],
        secondary_capacities=[Exercise.Capacity.STABILITY],
        movement_patterns=[Exercise.MovementPattern.HANG, Exercise.MovementPattern.GRIP],
        minimum_experience=Exercise.Experience.INTERMEDIATE,
        intensity=Exercise.Intensity.HIGH,
        intensity_notes="Esfuerzo sostenido.",
    )
    exercise.full_clean()
    exercise.save()
    ExercisePrecaution.objects.create(
        exercise=exercise,
        body_zone=ExercisePrecaution.BodyZone.SHOULDER,
        note="Revisar las restricciones de hombro.",
    )
    ExerciseParameter.objects.create(
        exercise=exercise, code=ExerciseParameter.Code.SETS, required=True
    )
    ExerciseParameter.objects.create(
        exercise=exercise,
        code=ExerciseParameter.Code.DURATION,
        required=True,
        max_value=60,
    )
    return exercise


def test_lists_exercise_with_planning_metadata(client, athlete, exercise):
    response = client.get(LIST_URL)

    assert response.status_code == 200
    assert response.json() == [
        {
            "id": exercise.pk,
            "name": "Suspensión",
            "description": "Colgarse de una barra.",
            "cues": ["Mantené el cuerpo estable."],
            "objectives": ["Entrenar la fuerza de agarre."],
            "primary_capacities": ["finger_strength"],
            "secondary_capacities": ["stability"],
            "movement_patterns": ["hang", "grip"],
            "minimum_experience": "intermediate",
            "intensity": "high",
            "intensity_notes": "Esfuerzo sostenido.",
            "parameters": [
                {
                    "code": "sets",
                    "type": "integer",
                    "unit": None,
                    "min": "1.000",
                    "max": "100.000",
                    "choices": [],
                    "pattern": None,
                    "required": True,
                },
                {
                    "code": "duration",
                    "type": "decimal",
                    "unit": "s",
                    "min": "1.000",
                    "max": "60.000",
                    "choices": [],
                    "pattern": None,
                    "required": True,
                },
            ],
            "precautions": [
                {"body_zone": "shoulder", "note": "Revisar las restricciones de hombro."},
            ],
            "is_excluded": False,
        }
    ]


@pytest.mark.parametrize(
    ("field", "constraint"),
    [
        ("objectives", "exercise_has_objectives"),
        ("primary_capacities", "exercise_has_primary_capacity"),
        ("movement_patterns", "exercise_has_movement_pattern"),
    ],
)
def test_exercise_requires_objectives_primary_capacity_and_pattern(exercise, field, constraint):
    setattr(exercise, field, [])

    with pytest.raises(IntegrityError, match=constraint), transaction.atomic():
        exercise.save(update_fields=[field])


def test_uses_profile_language_with_independent_spanish_fallback(client, athlete, exercise):
    AthleteProfile.objects.create(user=athlete, language=AthleteProfile.Language.ENGLISH)

    response = client.get(LIST_URL)

    assert response.status_code == 200
    item = response.json()[0]
    assert item["name"] == "Dead hang"
    assert item["description"] == "Colgarse de una barra."
    assert item["cues"] == ["Keep your body steady."]


def test_explicit_language_overrides_profile(client, athlete, exercise):
    AthleteProfile.objects.create(user=athlete, language=AthleteProfile.Language.SPANISH)
    exercise.description_en = "Hang from a bar."
    exercise.cues_en = []
    exercise.save(update_fields=["description_en", "cues_en"])

    response = client.get(LIST_URL, {"language": "en"})

    assert response.status_code == 200
    item = response.json()[0]
    assert item["name"] == "Dead hang"
    assert item["description"] == "Hang from a bar."
    assert item["cues"] == ["Mantené el cuerpo estable."]


def test_filters_by_primary_or_secondary_capacity_and_movement_pattern(client, athlete, exercise):
    squat = Exercise.objects.create(
        name_es="Sentadilla",
        description_es="Flexión de rodillas y caderas.",
        objectives=["Entrenar la fuerza de piernas."],
        primary_capacities=[Exercise.Capacity.STABILITY],
        movement_patterns=[Exercise.MovementPattern.SQUAT],
        minimum_experience=Exercise.Experience.BEGINNER,
        intensity=Exercise.Intensity.MODERATE,
    )
    for filters, expected in [
        ({"capacity": "finger_strength"}, [exercise.pk]),
        ({"capacity": "stability"}, [exercise.pk, squat.pk]),
        ({"pattern": "grip"}, [exercise.pk]),
        ({"capacity": "stability", "pattern": "squat"}, [squat.pk]),
        ({"capacity": "finger_strength", "pattern": "squat"}, []),
    ]:
        response = client.get(LIST_URL, filters)

        assert response.status_code == 200
        assert [item["id"] for item in response.json()] == expected


@pytest.mark.parametrize("parameter", ["capacity", "pattern", "language"])
def test_rejects_unknown_filter_values(client, athlete, parameter):
    response = client.get(LIST_URL, {parameter: "unknown"})

    assert response.status_code == 400
    assert set(response.json()) == {parameter}


def test_catalog_requires_authentication(client):
    assert client.get(LIST_URL).status_code == 401
