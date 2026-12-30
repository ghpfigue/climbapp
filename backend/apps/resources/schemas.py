"""Validation of equipment properties against the JSON Schema of their type."""

import re
from collections.abc import Iterator
from dataclasses import dataclass
from decimal import Decimal
from typing import Any, cast

from jsonschema.exceptions import SchemaError, ValidationError
from jsonschema.validators import Draft202012Validator, validator_for

from shared_kernel.measurements import FractionalCountError, Quantity, UnsupportedUnitError, canonical_unit


UNIT_KEYWORD = "x-unit"
STORAGE_DECIMAL_PLACES = 6

_SUBSCHEMA_MAPS = frozenset({"$defs", "definitions", "dependentSchemas", "patternProperties", "properties"})
_SUBSCHEMA_LISTS = frozenset({"allOf", "anyOf", "oneOf", "prefixItems"})
_SUBSCHEMAS = frozenset(
    {
        "additionalItems",
        "additionalProperties",
        "contains",
        "else",
        "if",
        "items",
        "not",
        "propertyNames",
        "then",
        "unevaluatedItems",
        "unevaluatedProperties",
    }
)


class EquipmentSchemaError(ValueError):
    """A properties schema does not follow the equipment catalog rules."""


@dataclass(frozen=True, slots=True)
class PropertyError:
    """A property of an equipment record that fails its type schema."""

    field: str
    code: str
    message: str


def validate_equipment_schema(schema: dict) -> None:
    """Check that a schema is a valid JSON Schema of an object with canonical units."""
    if not isinstance(schema, dict) or schema.get("type") != "object":
        raise EquipmentSchemaError("An equipment properties schema must define an object type")
    try:
        validator_for(schema, default=Draft202012Validator).check_schema(schema)
    except SchemaError as exc:
        raise EquipmentSchemaError(f"Invalid JSON Schema: {exc.message}") from exc
    for path, subschema in _walk(schema):
        _check_unit(path, subschema)


def validate_equipment_properties(schema: dict, properties: dict[str, Any]) -> list[PropertyError]:
    """Validate a properties object, reporting every failure under its property."""
    validator = validator_for(schema, default=Draft202012Validator)(schema)
    errors: list[PropertyError] = []
    for failure in validator.iter_errors(properties):
        fields = [str(failure.path[0])] if failure.path else _fields(schema, failure)
        errors.extend(PropertyError(field, str(failure.validator), failure.message) for field in fields)
    return list(dict.fromkeys(errors))


def clean_equipment_properties(
    schema: dict, properties: dict[str, Any]
) -> tuple[dict[str, Any], list[PropertyError]]:
    """Normalize a properties object and validate the result against its type schema.

    A quantity may arrive as {"value": ..., "unit": ...}; a bare number is already
    in the canonical unit that the schema declares for it.
    """
    normalized: dict[str, Any] = {}
    errors: list[PropertyError] = []
    for name, value in properties.items():
        try:
            normalized[name] = _normalize(schema.get("properties", {}).get(name), value)
        except _QuantityError as exc:
            normalized[name] = value
            errors.append(PropertyError(name, "quantity", str(exc)))
    unreadable = {error.field for error in errors}
    errors += [error for error in validate_equipment_properties(schema, normalized) if error.field not in unreadable]
    return normalized, errors


class _QuantityError(ValueError):
    """A quantity cannot be converted to the unit that its schema declares."""


def _normalize(schema: object, value: Any) -> Any:
    """Convert the quantities found under `properties` and `items`; leave the rest to the validator."""
    if not isinstance(schema, dict):
        return value
    if UNIT_KEYWORD in schema:
        return _normalize_quantity(schema[UNIT_KEYWORD], value)
    if isinstance(value, list):
        return [_normalize(schema.get("items"), item) for item in value]
    if isinstance(value, dict):
        subschemas = schema.get("properties", {})
        return {name: _normalize(subschemas.get(name), item) for name, item in value.items()}
    return value


def _normalize_quantity(canonical: str, value: Any) -> Any:
    amount: Any = value
    unit: Any = canonical
    if isinstance(value, dict):
        amount, unit = value.get("value"), value.get("unit")
        if set(value) != {"value", "unit"} or not _is_number(amount) or not isinstance(unit, str):
            raise _QuantityError("Enter a quantity with a numeric value and a unit.")
    elif not _is_number(value):
        return value
    try:
        quantity = Quantity.from_value(
            Decimal(str(amount)), unit, canonical_unit=canonical, decimal_places=STORAGE_DECIMAL_PLACES
        )
    except UnsupportedUnitError as exc:
        raise _QuantityError(f"Unit {unit!r} cannot be converted to {canonical!r}.") from exc
    except FractionalCountError as exc:
        raise _QuantityError("Enter a whole number.") from exc
    except ValueError as exc:
        raise _QuantityError("Enter a finite number.") from exc
    stored = quantity.value
    return int(stored) if stored == stored.to_integral_value() else float(stored)


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _walk(schema: dict, path: str = "") -> Iterator[tuple[str, dict]]:
    yield path, schema
    subschemas: list[tuple[str, object]] = []
    for keyword, value in schema.items():
        if keyword in _SUBSCHEMA_MAPS and isinstance(value, dict):
            subschemas += [(_join(path, keyword, name), item) for name, item in value.items()]
        elif keyword in _SUBSCHEMA_LISTS and isinstance(value, list):
            subschemas += [(_join(path, keyword), item) for item in value]
        elif keyword in _SUBSCHEMAS:
            subschemas.append((_join(path, keyword), value))
    for subschema_path, subschema in subschemas:
        if isinstance(subschema, dict):
            yield from _walk(subschema, subschema_path)


def _join(*parts: str) -> str:
    return ".".join(part for part in parts if part)


def _check_unit(path: str, subschema: dict) -> None:
    types = subschema.get("type")
    types = [types] if isinstance(types, str) else types or []
    unit = subschema.get(UNIT_KEYWORD)
    if unit is None:
        if "number" in types:
            raise EquipmentSchemaError(f"{path or 'schema'}: numeric properties must declare {UNIT_KEYWORD}")
        return
    if not isinstance(unit, str) or not {"number", "integer"}.intersection(types):
        raise EquipmentSchemaError(f"{path}: only numeric properties can declare {UNIT_KEYWORD}")
    try:
        canonical_unit(unit)
    except UnsupportedUnitError as exc:
        raise EquipmentSchemaError(f"{path}: {exc}") from exc


def _fields(schema: dict, failure: ValidationError) -> list[str]:
    instance = cast("dict[str, Any]", failure.instance)
    if failure.validator == "required":
        return [name for name in cast("list[str]", failure.validator_value) if name not in instance]
    if failure.validator == "additionalProperties":
        patterns = schema.get("patternProperties", {})
        return [
            key
            for key in instance
            if key not in schema.get("properties", {}) and not any(re.search(pattern, key) for pattern in patterns)
        ]
    return [""]

