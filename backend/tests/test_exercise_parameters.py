from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from shared_kernel.measurements import Unit

from apps.exercises.models import (
    PARAMETER_DEFINITIONS,
    TEMPO_PATTERN,
    Exercise,
    ExerciseParameter,
    ParameterValueType,
)
from apps.exercises.parameters import validate_parameters


pytestmark = pytest.mark.django_db
LIST_URL = "/api/exercises"
Code = ExerciseParameter.Code
UNSUPPORTED = "This exercise does not support this parameter."


@pytest.fixture
def athlete(client):
    user = get_user_model().objects.create_user(username="athlete")
    client.force_login(user)
    return user


def build_exercise(**overrides):
    fields = {
        "name_es": "Dominadas",
        "description_es": "Colgarse de una barra y subir el cuerpo.",
        "objectives": ["Entrenar la fuerza de tracción."],
        "primary_capacities": [Exercise.Capacity.STRENGTH],
        "movement_patterns": [Exercise.MovementPattern.PULL],
        "minimum_experience": Exercise.Experience.INTERMEDIATE,
        "intensity": Exercise.Intensity.HIGH,
    }
    return Exercise.objects.create(**(fields | overrides))


def define(exercise, code, **attrs):
    parameter = ExerciseParameter(exercise=exercise, code=code, **attrs)
    parameter.full_clean()
    parameter.save()
    return parameter


@pytest.fixture
def exercise():
    exercise = build_exercise()
    define(exercise, Code.SETS, required=True)
    define(exercise, Code.REPS, required=True, max_value=Decimal(30))
    define(exercise, Code.LOAD, max_value=Decimal(40))
    define(exercise, Code.DURATION, max_value=Decimal(60))
    define(exercise, Code.REST)
    define(exercise, Code.RPE, required=True)
    define(exercise, Code.RIR)
    define(exercise, Code.TEMPO)
    define(exercise, Code.GRIP, allowed_values=["pronated", "supinated", "neutral"])
    define(exercise, Code.EDGE, max_value=Decimal(45))
    return exercise


def test_every_parameter_code_declares_a_type_a_unit_and_a_range():
    assert set(Code.values) == set(PARAMETER_DEFINITIONS)
    for definition in PARAMETER_DEFINITIONS.values():
        if definition.unit is not None:
            assert Unit(definition.unit)
        if definition.value_type in (
            ParameterValueType.CHOICE,
            ParameterValueType.TEXT,
        ):
            assert definition.minimum is None and definition.maximum is None
        else:
            assert definition.minimum is not None and definition.maximum is not None
            assert Decimal(0) <= definition.minimum <= definition.maximum
    assert PARAMETER_DEFINITIONS["rpe"].maximum == Decimal(10)
    assert PARAMETER_DEFINITIONS["rir"].minimum == Decimal(0)
    assert PARAMETER_DEFINITIONS["tempo"].pattern


def test_lists_supported_parameters_with_type_unit_and_range(client, athlete):
    hang = build_exercise(name_es="Suspensión")
    define(hang, Code.SETS, required=True)
    define(
        hang, Code.DURATION, required=True, min_value=Decimal(5), max_value=Decimal(60)
    )
    define(hang, Code.LOAD)
    define(hang, Code.EDGE, max_value=Decimal(45))
    define(hang, Code.GRIP, allowed_values=["open_hand", "half_crimp", "full_crimp"])
    define(hang, Code.TEMPO)
    plain = build_exercise(name_es="Plancha")

    response = client.get(LIST_URL)

    assert response.status_code == 200
    items = {item["id"]: item for item in response.json()}
    assert items[plain.pk]["parameters"] == []
    assert items[hang.pk]["parameters"] == [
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
            "min": "5.000",
            "max": "60.000",
            "choices": [],
            "pattern": None,
            "required": True,
        },
        {
            "code": "load",
            "type": "decimal",
            "unit": "kg",
            "min": "0.000",
            "max": "2000.000",
            "choices": [],
            "pattern": None,
            "required": False,
        },
        {
            "code": "edge",
            "type": "decimal",
            "unit": "mm",
            "min": "0.000",
            "max": "45.000",
            "choices": [],
            "pattern": None,
            "required": False,
        },
        {
            "code": "grip",
            "type": "choice",
            "unit": None,
            "min": None,
            "max": None,
            "choices": ["open_hand", "half_crimp", "full_crimp"],
            "pattern": None,
            "required": False,
        },
        {
            "code": "tempo",
            "type": "text",
            "unit": None,
            "min": None,
            "max": None,
            "choices": [],
            "pattern": TEMPO_PATTERN,
            "required": False,
        },
    ]


@pytest.mark.parametrize(
    ("code", "attrs", "field"),
    [
        (Code.RPE, {"max_value": Decimal(11)}, "max_value"),
        (Code.RIR, {"min_value": Decimal(-1)}, "min_value"),
        (Code.LOAD, {"max_value": Decimal(5000)}, "max_value"),
        (Code.RPE, {"min_value": Decimal(8), "max_value": Decimal(6)}, "max_value"),
        (Code.GRIP, {}, "allowed_values"),
        (Code.GRIP, {"allowed_values": ["open", "open"]}, "allowed_values"),
        (Code.GRIP, {"allowed_values": ["open", " "]}, "allowed_values"),
        (Code.LOAD, {"allowed_values": ["open"]}, "allowed_values"),
        (Code.TEMPO, {"max_value": Decimal(9)}, "max_value"),
    ],
)
def test_rejects_definitions_outside_the_catalog(code, attrs, field):
    with pytest.raises(ValidationError) as exc:
        ExerciseParameter(exercise=build_exercise(), code=code, **attrs).full_clean()

    assert set(exc.value.error_dict) == {field}


def test_accepts_definitions_that_narrow_the_catalog():
    exercise = build_exercise()

    parameter = define(
        exercise, Code.RPE, min_value=Decimal("6.5"), max_value=Decimal(9)
    )

    assert parameter.minimum == Decimal("6.500")
    assert parameter.maximum == Decimal("9.000")


def test_database_rejects_a_repeated_parameter_code(exercise):
    with pytest.raises(IntegrityError, match="unique"), transaction.atomic():
        exercise.parameters.create(code=Code.REPS)


@pytest.mark.parametrize(
    ("code", "attrs", "constraint"),
    [
        (
            Code.LOAD,
            {"min_value": Decimal(10), "max_value": Decimal(5)},
            "ordered_range",
        ),
        (Code.TEMPO, {"max_value": Decimal(9)}, "range_only_for_measures"),
        (Code.GRIP, {}, "choice_requires_values"),
        (Code.LOAD, {"allowed_values": ["open"]}, "values_only_for_choice"),
    ],
)
def test_database_rejects_inconsistent_definitions(code, attrs, constraint):
    exercise = build_exercise()

    with pytest.raises(IntegrityError, match=constraint), transaction.atomic():
        exercise.parameters.create(code=code, **attrs)


def test_rejects_unsupported_parameters(exercise):
    assert validate_parameters(exercise, {"reps": 8, "assistance": 10, "pace": 5}) == {
        "assistance": [UNSUPPORTED],
        "pace": [UNSUPPORTED],
    }


def test_rejects_out_of_range_values_with_an_error_per_parameter(exercise):
    values = {
        "sets": 0,
        "reps": 31,
        "load": -2.5,
        "duration": 61,
        "edge": 46,
        "rest": 3601,
    }

    assert validate_parameters(exercise, values) == {
        "sets": ["Must be at least 1."],
        "reps": ["Must be at most 30 reps."],
        "load": ["Must be at least 0 kg."],
        "duration": ["Must be at most 60 s."],
        "edge": ["Must be at most 45 mm."],
        "rest": ["Must be at most 3600 s."],
    }


def test_accepts_supported_values_within_range(exercise):
    values = {
        "sets": 3,
        "reps": 8,
        "load": Decimal("20.5"),
        "duration": 45,
        "rest": 0,
        "rpe": 8.5,
        "rir": 0,
        "tempo": "3-1-1-0",
        "grip": "neutral",
        "edge": 20,
    }

    assert validate_parameters(exercise, values) == {}


def test_presence_of_a_required_parameter_is_decided_by_the_caller(exercise):
    assert validate_parameters(exercise, {}) == {}
    assert validate_parameters(exercise, {"reps": None, "rpe": None}) == {}
    assert {
        parameter.code for parameter in exercise.parameters.filter(required=True)
    } == {
        "sets",
        "reps",
        "rpe",
    }


@pytest.mark.parametrize(
    ("values", "expected"),
    [
        ({"rpe": 11}, {"rpe": ["Must be at most 10."]}),
        ({"rpe": 10.5}, {"rpe": ["Must be at most 10."]}),
        ({"rpe": "11"}, {"rpe": ["Must be at most 10."]}),
        ({"rpe": 0.5}, {"rpe": ["Must be at least 1."]}),
        ({"rir": -1}, {"rir": ["Must be at least 0."]}),
        ({"rir": -0.5}, {"rir": ["Must be at least 0."]}),
        ({"rir": 11}, {"rir": ["Must be at most 10."]}),
        (
            {"rpe": 11, "rir": -1},
            {"rpe": ["Must be at most 10."], "rir": ["Must be at least 0."]},
        ),
    ],
)
def test_rejects_effort_scales_outside_their_limits(exercise, values, expected):
    assert validate_parameters(exercise, values) == expected


@pytest.mark.parametrize("values", [{"rpe": 1}, {"rpe": 10}, {"rir": 0}, {"rir": 10}])
def test_accepts_the_ends_of_the_effort_scales(exercise, values):
    assert validate_parameters(exercise, values) == {}


def test_effort_scales_hold_even_when_a_definition_is_widened(exercise):
    exercise.parameters.filter(code__in=[Code.RPE, Code.RIR]).update(
        min_value=Decimal(-5), max_value=Decimal(15)
    )

    assert validate_parameters(exercise, {"rpe": 11}) == {
        "rpe": ["Must be at most 10."]
    }
    assert validate_parameters(exercise, {"rir": -1}) == {
        "rir": ["Must be at least 0."]
    }
    assert validate_parameters(exercise, {"rpe": 10, "rir": 0}) == {}


@pytest.mark.parametrize(
    ("code", "value"),
    [
        ("sets", 2.5),
        ("sets", True),
        ("sets", "three"),
        ("reps", "eight"),
        ("load", "heavy"),
        ("load", True),
        ("rpe", "hard"),
        ("grip", "crimp"),
        ("grip", 3),
        ("tempo", "fast"),
        ("tempo", "3-1-1-0-1"),
        ("tempo", 3010),
    ],
)
def test_rejects_values_with_an_invalid_type_or_outside_the_allowed_ones(
    exercise, code, value
):
    assert list(validate_parameters(exercise, {code: value})) == [code]


@pytest.mark.parametrize(
    ("code", "value"),
    [
        ("sets", "3"),
        ("load", "20.5"),
        ("rpe", "9.5"),
        ("tempo", "3010"),
        ("tempo", "30X0"),
    ],
)
def test_accepts_numbers_written_as_strings_and_compact_tempo(exercise, code, value):
    assert validate_parameters(exercise, {code: value}) == {}


def test_converts_qualified_values_to_the_canonical_unit_before_the_range(
    exercise,
):
    assert validate_parameters(exercise, {"load": {"value": 20, "unit": "lb"}}) == {}
    assert (
        validate_parameters(exercise, {"duration": {"value": "0.5", "unit": "min"}})
        == {}
    )
    assert validate_parameters(exercise, {"load": {"value": 100, "unit": "lb"}}) == {
        "load": ["Must be at most 40 kg."]
    }
    assert validate_parameters(exercise, {"duration": {"value": 2, "unit": "min"}}) == {
        "duration": ["Must be at most 60 s."]
    }


@pytest.mark.parametrize(
    ("code", "value", "error"),
    [
        ("load", {"value": 10, "unit": "s"}, "Unsupported unit: 's'."),
        ("load", {"value": 10, "unit": "stone"}, "Unsupported unit: 'stone'."),
        ("reps", {"value": 7.5, "unit": "reps"}, "Enter a whole number."),
        (
            "load",
            {"value": "heavy", "unit": "kg"},
            "Enter a value with a number and a unit.",
        ),
        ("load", {"value": 10}, "Enter a value with a number and a unit."),
        ("rpe", {"value": 8, "unit": "points"}, "Enter a number."),
    ],
)
def test_rejects_qualified_values_with_an_invalid_unit_or_value(
    exercise, code, value, error
):
    assert validate_parameters(exercise, {code: value}) == {code: [error]}
