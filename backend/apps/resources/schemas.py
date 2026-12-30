"""Validation of equipment properties against the JSON Schema of their type."""

import re
from collections.abc import Iterator, Mapping
from dataclasses import dataclass
from decimal import Decimal
from typing import Any, cast

from jsonschema.exceptions import SchemaError, ValidationError
from jsonschema.validators import Draft202012Validator, validator_for

from shared_kernel.measurements import FractionalCountError, Quantity, UnsupportedUnitError, canonical_unit


DRAFT = "https://json-schema.org/draft/2020-12/schema"
UNIT_KEYWORD = "x-unit"
STORAGE_DECIMAL_PLACES = 6

MAX_CUSTOM_PROPERTIES = 50
MAX_CUSTOM_OPTIONS = 100
MAX_CUSTOM_NAME_LENGTH = 64
MAX_CUSTOM_TEXT_LENGTH = 500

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

# Athletes write their own schemas, so they are limited to keywords that are cheap to evaluate and that
# `clean_equipment_properties` understands. References and regular expressions are left out on purpose.
_CUSTOM_ROOT_KEYWORDS = frozenset({"$schema", "type", "additionalProperties", "required", "properties"})
_CUSTOM_ANNOTATIONS = frozenset({"type", "title", "description"})
_CUSTOM_NUMBER_KEYWORDS = _CUSTOM_ANNOTATIONS | {
    UNIT_KEYWORD,
    "minimum",
    "maximum",
    "exclusiveMinimum",
    "exclusiveMaximum",
}
_CUSTOM_SCALAR_KEYWORDS = {
    "string": _CUSTOM_ANNOTATIONS | {"enum", "minLength", "maxLength"},
    "number": _CUSTOM_NUMBER_KEYWORDS,
    "integer": _CUSTOM_NUMBER_KEYWORDS,
    "boolean": _CUSTOM_ANNOTATIONS,
}
_CUSTOM_KEYWORDS = {
    **_CUSTOM_SCALAR_KEYWORDS,
    "array": _CUSTOM_ANNOTATIONS | {"items", "uniqueItems", "minItems", "maxItems"},
}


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


def clean_custom_schema(schema: object) -> dict[str, Any]:
    """Complete and check a schema written by an athlete.

    It must be a flat object of text, numeric, boolean and list properties that
    admits nothing else.
    """
    if not isinstance(schema, dict):
        raise EquipmentSchemaError("Enter a JSON Schema object")
    _check_keywords("schema", schema, _CUSTOM_ROOT_KEYWORDS)
    cleaned = {
        "$schema": DRAFT,
        "type": "object",
        "additionalProperties": False,
        "required": [],
        "properties": {},
        **schema,
    }
    if cleaned["$schema"] != DRAFT:
        raise EquipmentSchemaError(f"$schema must be {DRAFT!r}")
    if cleaned["additionalProperties"] is not False:
        raise EquipmentSchemaError("additionalProperties must be false")
    properties = cleaned["properties"]
    if not isinstance(properties, dict):
        raise EquipmentSchemaError("properties must be an object")
    if len(properties) > MAX_CUSTOM_PROPERTIES:
        raise EquipmentSchemaError(f"A type admits up to {MAX_CUSTOM_PROPERTIES} properties")
    for name, subschema in properties.items():
        if not name.strip() or len(name) > MAX_CUSTOM_NAME_LENGTH:
            raise EquipmentSchemaError(f"Property names must have between 1 and {MAX_CUSTOM_NAME_LENGTH} characters")
        _check_texts("properties", [name])
        _check_custom_property(f"properties.{name}", subschema, _CUSTOM_KEYWORDS)
    validate_equipment_schema(cleaned)
    if undefined := [name for name in cleaned["required"] if name not in properties]:
        raise EquipmentSchemaError(f"required: undefined properties {undefined}")
    return cleaned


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
            continue
        if not all(_is_storable(text) for text in _texts(value)):
            errors.append(PropertyError(name, "characters", "The text contains characters that are not allowed."))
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


def _is_storable(text: str) -> bool:
    """Tell whether PostgreSQL can keep a text in JSON: it admits neither NUL nor lone surrogates."""
    return not any(character == "\0" or "\ud800" <= character <= "\udfff" for character in text)


def _texts(value: object) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield str(key)
            yield from _texts(item)
    elif isinstance(value, list):
        for item in value:
            yield from _texts(item)


def _check_custom_property(path: str, subschema: object, keywords_by_type: Mapping[str, frozenset[str]]) -> None:
    if not isinstance(subschema, dict):
        raise EquipmentSchemaError(f"{path}: must be an object")
    kind = subschema.get("type")
    if not isinstance(kind, str) or kind not in keywords_by_type:
        raise EquipmentSchemaError(f"{path}: type must be one of {', '.join(keywords_by_type)}")
    _check_keywords(path, subschema, keywords_by_type[kind])
    _check_texts(path, [value for value in subschema.values() if isinstance(value, str)])
    if "enum" in subschema:
        options = subschema["enum"]
        if (
            not isinstance(options, list)
            or not 1 <= len(options) <= MAX_CUSTOM_OPTIONS
            or not all(isinstance(option, str) for option in options)
        ):
            raise EquipmentSchemaError(f"{path}: enum must list between 1 and {MAX_CUSTOM_OPTIONS} texts")
        _check_texts(path, options)
    if kind == "array":
        if "items" not in subschema:
            raise EquipmentSchemaError(f"{path}: lists must declare items")
        _check_custom_property(f"{path}.items", subschema["items"], _CUSTOM_SCALAR_KEYWORDS)


def _check_keywords(path: str, schema: dict, allowed: frozenset[str]) -> None:
    if unsupported := sorted(set(schema) - allowed):
        raise EquipmentSchemaError(f"{path}: unsupported keywords {unsupported}")


def _check_texts(path: str, texts: list[str]) -> None:
    if any(len(text) > MAX_CUSTOM_TEXT_LENGTH for text in texts):
        raise EquipmentSchemaError(f"{path}: texts admit up to {MAX_CUSTOM_TEXT_LENGTH} characters")
    if not all(_is_storable(text) for text in texts):
        raise EquipmentSchemaError(f"{path}: a text contains characters that are not allowed")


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

