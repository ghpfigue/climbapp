from collections.abc import Mapping
from decimal import Decimal
from typing import Any

from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from apps.exercises.models import (
    PARAMETER_DEFINITIONS,
    Exercise,
    ExerciseParameter,
    ParameterValueType,
)
from apps.exercises.parameters import normalize_parameters, validate_parameters


LOAD = ExerciseParameter.Code.LOAD.value
# Unit of a load relative to the athlete's maximum in the exercise.
PERCENT_OF_MAXIMUM = "%"
_percentage = serializers.DecimalField(
    max_digits=5, decimal_places=2, min_value=Decimal(1), max_value=Decimal(200)
)


def clean_prescription(exercise: Exercise, values: Mapping[str, Any]) -> dict[str, Any]:
    """Check the parameters of a prescription and return them as they are stored.

    A load is absolute, or relative when its unit is `PERCENT_OF_MAXIMUM`. The load
    range of the exercise is in kilograms, so it only limits absolute loads.
    """
    given = {code: value for code, value in values.items() if value is not None}
    supported = {parameter.code: parameter for parameter in exercise.parameters.all()}

    relative_load = None
    load = given.get(LOAD)
    if (
        LOAD in supported
        and isinstance(load, Mapping)
        and load.get("unit") == PERCENT_OF_MAXIMUM
    ):
        relative_load = given.pop(LOAD)

    errors: dict[str, Any] = dict(validate_parameters(exercise, given))
    if relative_load is not None:
        try:
            percentage = _percentage.run_validation(relative_load.get("value"))
        except serializers.ValidationError as error:
            errors[LOAD] = error.detail
    for code, parameter in supported.items():
        if parameter.required and values.get(code) is None:
            errors[code] = [_("This exercise requires this parameter.")]
    if errors:
        raise serializers.ValidationError(errors)

    cleaned = normalize_parameters(exercise, given)
    if relative_load is not None:
        cleaned[LOAD] = {"value": float(percentage), "unit": PERCENT_OF_MAXIMUM}
    return cleaned


def _parameter_schema(code: str) -> dict[str, Any]:
    definition = PARAMETER_DEFINITIONS[code]
    if definition.value_type in (ParameterValueType.CHOICE, ParameterValueType.TEXT):
        return {"type": "string"}
    number = {
        "type": "integer"
        if definition.value_type == ParameterValueType.INTEGER
        else "number"
    }
    if definition.unit is None:
        return number
    return {
        "type": "object",
        "properties": {"value": number, "unit": {"type": "string"}},
        "required": ["value", "unit"],
    }


PARAMETERS_SCHEMA = {
    "type": "object",
    "properties": {code: _parameter_schema(code) for code in PARAMETER_DEFINITIONS},
    "additionalProperties": False,
}
