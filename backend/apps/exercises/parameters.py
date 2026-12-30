import re
from collections.abc import Mapping
from decimal import Decimal, InvalidOperation
from typing import TYPE_CHECKING

from shared_kernel.measurements import (
    FractionalCountError,
    Quantity,
    UnsupportedUnitError,
)

from .models import ExerciseParameter, ParameterValueType

if TYPE_CHECKING:
    from .models import Exercise

CONVERSION_DECIMAL_PLACES = 6
# Far beyond any parameter; larger exponents would make exact conversions very costly.
MAX_MAGNITUDE = 30
_TYPE_ERRORS: dict[str, str] = {
    ParameterValueType.INTEGER: "Enter a whole number.",
    ParameterValueType.DECIMAL: "Enter a number.",
}


def _decimal(value: object) -> Decimal | None:
    """Return a finite decimal for a number or a decimal string, else None."""
    if isinstance(value, bool) or not isinstance(value, (int, float, str, Decimal)):
        return None
    try:
        amount = Decimal(str(value))
    except InvalidOperation:
        return None
    if not amount.is_finite() or abs(amount.adjusted()) > MAX_MAGNITUDE:
        return None
    return amount


def _amount(value: Decimal, parameter: ExerciseParameter) -> str:
    text = f"{value.normalize():f}"
    return f"{text} {parameter.unit}" if parameter.unit else text


def _check_range(parameter: ExerciseParameter, amount: Decimal) -> str | None:
    minimum, maximum = parameter.minimum, parameter.maximum
    if minimum is not None and amount < minimum:
        return f"Must be at least {_amount(minimum, parameter)}."
    if maximum is not None and amount > maximum:
        return f"Must be at most {_amount(maximum, parameter)}."
    return None


def _validate_value(parameter: ExerciseParameter, value: object) -> str | None:
    value_type = parameter.value_type
    if isinstance(value, Mapping):
        if parameter.unit is None:
            return _TYPE_ERRORS.get(value_type, "Enter a valid value.")
        amount = _decimal(value.get("value"))
        unit = value.get("unit")
        if amount is None or not isinstance(unit, str):
            return "Enter a value with a number and a unit."
        try:
            quantity = Quantity.from_value(
                amount,
                unit,
                decimal_places=CONVERSION_DECIMAL_PLACES,
                canonical_unit=parameter.unit,
            )
        except UnsupportedUnitError:
            return f"Unsupported unit: {unit!r}."
        except FractionalCountError:
            return _TYPE_ERRORS[ParameterValueType.INTEGER]
        except ValueError:
            return _TYPE_ERRORS[ParameterValueType.DECIMAL]
        return _check_range(parameter, quantity.value)

    if value_type == ParameterValueType.CHOICE:
        if isinstance(value, str) and value in parameter.choices:
            return None
        return f"Must be one of: {', '.join(parameter.choices)}."
    if value_type == ParameterValueType.TEXT:
        if (
            isinstance(value, str)
            and parameter.pattern
            and re.fullmatch(parameter.pattern, value)
        ):
            return None
        example = parameter.definition.example
        return (
            f"Enter a valid value, e.g. {example}."
            if example
            else "Enter a valid value."
        )
    amount = _decimal(value)
    if amount is None:
        return _TYPE_ERRORS[value_type]
    if (
        value_type == ParameterValueType.INTEGER
        and amount != amount.to_integral_value()
    ):
        return _TYPE_ERRORS[ParameterValueType.INTEGER]
    return _check_range(parameter, amount)


def validate_parameters(
    exercise: Exercise, values: Mapping[str, object]
) -> dict[str, list[str]]:
    """Return the errors per parameter of a prescription or a logged result.

    Keys name the offending parameters; the result is empty when the exercise
    supports every parameter and each value has a valid type, unit and range.
    A quantity may arrive as {"value": ..., "unit": ...} to be converted to its
    canonical unit; other values are counts, scores or labels.
    """
    parameters = {parameter.code: parameter for parameter in exercise.parameters.all()}
    errors: dict[str, list[str]] = {}
    for code, value in values.items():
        if value is None:
            continue
        parameter = parameters.get(code)
        if parameter is None:
            errors[code] = ["This exercise does not support this parameter."]
            continue
        if error := _validate_value(parameter, value):
            errors[code] = [error]
    return errors


def _json_number(value: Decimal) -> int | float:
    return int(value) if value == value.to_integral_value() else float(value)


def normalize_parameters(
    exercise: Exercise, values: Mapping[str, object]
) -> dict[str, object]:
    """Return values accepted by `validate_parameters` in the form they are stored.

    Quantities become {"value": ..., "unit": ...} in their canonical unit, also when
    they arrive as a bare number. Counts and scores are numbers, and labels are text.
    Absent values are left out.
    """
    parameters = {parameter.code: parameter for parameter in exercise.parameters.all()}
    normalized: dict[str, object] = {}
    for code, value in values.items():
        if value is None:
            continue
        parameter = parameters[code]
        if parameter.value_type in (ParameterValueType.CHOICE, ParameterValueType.TEXT):
            normalized[code] = value
            continue
        unit = parameter.unit
        amount = _decimal(value["value"] if isinstance(value, Mapping) else value)
        if amount is None:
            raise ValueError(f"Invalid value for {code!r}")
        if unit is None:
            normalized[code] = _json_number(amount)
            continue
        quantity = Quantity.from_value(
            amount,
            value["unit"] if isinstance(value, Mapping) else unit,
            decimal_places=CONVERSION_DECIMAL_PLACES,
            canonical_unit=unit,
        )
        normalized[code] = {"value": _json_number(quantity.value), "unit": unit}
    return normalized


def _canonical_value(parameter: ExerciseParameter, value: object) -> int | str:
    if parameter.value_type in (ParameterValueType.CHOICE, ParameterValueType.TEXT):
        return str(value)
    if isinstance(value, Mapping):
        amount, unit = _decimal(value["value"]), value["unit"]
    else:
        amount, unit = _decimal(value), parameter.unit
    if amount is None:
        raise ValueError(f"Invalid value for {parameter.code!r}")
    if unit is not None and parameter.unit is not None:
        amount = Quantity.from_value(
            amount,
            unit,
            decimal_places=CONVERSION_DECIMAL_PLACES,
            canonical_unit=parameter.unit,
        ).value
    if parameter.value_type == ParameterValueType.INTEGER:
        return int(amount)
    return f"{round(amount, CONVERSION_DECIMAL_PLACES).normalize():f}"


def canonical_parameters(
    exercise: Exercise, values: Mapping[str, object]
) -> dict[str, int | str]:
    """Return values accepted by validate_parameters as they are stored.

    Quantities are converted to their canonical unit, whole numbers become integers
    and other numbers decimal strings. Parameters without a value are left out.
    """
    parameters = {parameter.code: parameter for parameter in exercise.parameters.all()}
    return {
        code: _canonical_value(parameters[code], value)
        for code, value in values.items()
        if value is not None
    }
