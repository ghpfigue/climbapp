"""Validation of equipment properties against the JSON Schema of their type."""

import re
from collections.abc import Iterator
from dataclasses import dataclass
from typing import Any, cast

from jsonschema.exceptions import SchemaError, ValidationError
from jsonschema.validators import Draft202012Validator, validator_for

from shared_kernel.measurements import UnsupportedUnitError, canonical_unit


UNIT_KEYWORD = "x-unit"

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

