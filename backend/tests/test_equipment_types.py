import re
from zoneinfo import ZoneInfo

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.utils import timezone
from rest_framework.test import APIClient

from apps.profile.models import AthleteProfile
from apps.resources.catalog import (
    CATALOG,
    add_schema_version,
    load_catalog,
    register_equipment_type,
)
from apps.resources.models import EquipmentType, EquipmentTypeSchemaVersion
from apps.resources.schemas import EquipmentSchemaError, validate_equipment_properties
from shared_kernel.measurements import Unit, canonical_unit

CORDOBA = ZoneInfo("America/Argentina/Cordoba")


EQUIPMENT_TYPES_URL = "/api/equipment-types"

SEEDED_TYPES = [
    ("dumbbells", "Mancuernas"),
    ("barbell_and_plates", "Barra y discos"),
    ("resistance_bands", "Bandas de resistencia"),
    ("pull_up_bar", "Barra de dominadas"),
    ("hangboard", "Hangboard"),
    ("campus_board", "Campus board"),
    ("kettlebells", "Kettlebells"),
    ("rings", "Anillas"),
    ("suspension_trainer", "TRX (entrenador de suspensión)"),
    ("bench", "Banco de entrenamiento"),
    ("wall_bars", "Espalderas"),
    ("climbing_wall", "Muro de escalada"),
    ("machines", "Máquinas y poleas"),
]

BLOCKS_SCHEMA: dict = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "additionalProperties": False,
    "required": ["available_loads"],
    "properties": {
        "available_loads": {
            "type": "array",
            "uniqueItems": True,
            "items": {"type": "number", "x-unit": "kg", "exclusiveMinimum": 0},
        },
        "load_step": {"type": "number", "x-unit": "kg", "exclusiveMinimum": 0},
        "hold_depths": {"type": "array", "items": {"type": "number", "x-unit": "m"}},
        "grip_types": {"type": "array", "items": {"type": "string", "enum": ["crimp", "pinch", "sloper"]}},
        "resistance_levels": {"type": "array", "items": {"type": "string", "enum": ["soft", "hard"]}},
    },
}


@pytest.fixture
def athlete():
    return get_user_model().objects.create_user(
        username="athlete", password="Athlete passphrase 35!"
    )


@pytest.fixture
def athlete_client(athlete):
    client = APIClient()
    client.force_login(athlete)
    return client


def equipment_type_url(equipment_type):
    return f"{EQUIPMENT_TYPES_URL}/{equipment_type.pk}"


def declared_units(schema):
    if isinstance(schema, dict):
        return [schema["x-unit"]] if "x-unit" in schema else [
            unit for value in schema.values() for unit in declared_units(value)
        ]
    if isinstance(schema, list):
        return [unit for value in schema for unit in declared_units(value)]
    return []


def register_blocks(owner=None):
    return register_equipment_type(slug="blocks", name="Bloques de agarre", schema=BLOCKS_SCHEMA, owner=owner)


def current_schema_of(equipment_type):
    assert equipment_type.current_schema is not None
    return equipment_type.current_schema


@pytest.mark.django_db
@pytest.mark.parametrize(("slug", "name"), SEEDED_TYPES)
def test_migrations_seed_the_common_equipment_types(slug, name):
    equipment_type = EquipmentType.objects.get(slug=slug, owner=None)
    current_schema = current_schema_of(equipment_type)

    assert equipment_type.name == name
    assert current_schema.number == 1
    assert current_schema.schema["type"] == "object"


@pytest.mark.django_db
def test_loading_the_seed_data_again_creates_nothing():
    versions = EquipmentTypeSchemaVersion.objects.count()

    assert load_catalog() == 0
    assert EquipmentTypeSchemaVersion.objects.count() == versions == len(CATALOG)


@pytest.mark.django_db
@pytest.mark.parametrize("definition", CATALOG, ids=lambda definition: definition["slug"])
def test_seeded_numeric_properties_use_canonical_units(definition):
    units = declared_units(definition["schema"])

    for unit in units:
        assert canonical_unit(unit).value == unit


@pytest.mark.django_db
def test_seeded_types_express_mass_length_and_angles_in_kernel_units():
    units = {unit for definition in CATALOG for unit in declared_units(definition["schema"])}

    assert units == {Unit.KILOGRAM.value, Unit.METER.value, Unit.DEGREE.value}


@pytest.mark.django_db
def test_registers_a_type_with_its_properties_schema_without_migrations(athlete, athlete_client):
    equipment_type = register_blocks()

    assert current_schema_of(equipment_type).schema == BLOCKS_SCHEMA
    call_command("makemigrations", "resources", "--check", "--dry-run", "--noinput", verbosity=0)

    response = athlete_client.get(EQUIPMENT_TYPES_URL)

    assert response.status_code == 200
    assert response.json()[-1] == {
        "id": equipment_type.pk,
        "owner": None,
        "slug": "blocks",
        "name": "Bloques de agarre",
        "description": "",
        "schema_version": 1,
        "properties_schema": BLOCKS_SCHEMA,
        "created_at": timezone.localtime(equipment_type.created_at, CORDOBA).isoformat(),
        "updated_at": timezone.localtime(equipment_type.updated_at, CORDOBA).isoformat(),
    }


@pytest.mark.django_db
def test_registered_properties_validate_against_the_type_schema():
    schema = current_schema_of(register_blocks()).schema

    assert validate_equipment_properties(schema, {"available_loads": [2.5, 5], "grip_types": ["crimp"]}) == []


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("properties", "expected"),
    [
        ({}, [("available_loads", "required")]),
        (
            {"available_loads": [5, 5]},
            [("available_loads", "uniqueItems")],
        ),
        (
            {"available_loads": [5, "10"]},
            [("available_loads", "type")],
        ),
        (
            {"available_loads": [-5]},
            [("available_loads", "exclusiveMinimum")],
        ),
        ({"available_loads": [5], "load_step": "2.5"}, [("load_step", "type")]),
        ({"available_loads": [5], "grip_types": ["jug"]}, [("grip_types", "enum")]),
        (
            {"available_loads": [5], "grip_types": ["jug"], "colour": "red"},
            [("colour", "additionalProperties"), ("grip_types", "enum")],
        ),
    ],
)
def test_properties_outside_the_schema_are_rejected_by_field(properties, expected):
    schema = current_schema_of(register_blocks()).schema

    errors = validate_equipment_properties(schema, properties)

    assert [(error.field, error.code) for error in errors] == expected
    assert all(error.message for error in errors)


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("schema", "message"),
    [
        ({"type": "array"}, "must define an object type"),
        ({"type": "object", "properties": {"load": {"type": "number"}}}, "must declare x-unit"),
        (
            {"type": "object", "properties": {"load": {"type": "kilograms"}}},
            "Invalid JSON Schema",
        ),
        ({"type": "object", "properties": {"load": {"type": "number", "x-unit": "lb"}}}, "not a canonical"),
        ({"type": "object", "properties": {"load": {"type": "number", "x-unit": "stone"}}}, "Unsupported unit"),
        (
            {
                "type": "object",
                "properties": {"loads": {"type": "array", "items": {"type": "number"}}},
            },
            "properties.loads.items: numeric properties must declare x-unit",
        ),
        (
            {"type": "object", "properties": {"label": {"type": "string", "x-unit": "kg"}}},
            "only numeric properties can declare x-unit",
        ),
    ],
)
def test_schemas_that_break_the_catalog_rules_are_not_registered(schema, message):
    with pytest.raises(EquipmentSchemaError, match=re.escape(message)):
        register_equipment_type(slug="invalid", name="Inválido", schema=schema)

    assert not EquipmentType.objects.filter(slug="invalid").exists()


@pytest.mark.django_db
def test_counts_without_a_unit_are_still_valid():
    schema = {
        "type": "object",
        "properties": {"rungs": {"type": "integer", "minimum": 1}},
    }

    assert validate_equipment_properties(schema, {"rungs": 3}) == []
    assert [error.code for error in validate_equipment_properties(schema, {"rungs": 0})] == ["minimum"]


@pytest.mark.django_db
def test_new_schema_version_becomes_current_and_keeps_the_earlier_one():
    equipment_type = register_blocks()
    first = current_schema_of(equipment_type)

    second = add_schema_version(
        equipment_type,
        {
            **BLOCKS_SCHEMA,
            "properties": {**BLOCKS_SCHEMA["properties"], "colour": {"type": "string"}},
        },
    )

    equipment_type.refresh_from_db()
    first.refresh_from_db()
    assert (first.number, second.number) == (1, 2)
    assert equipment_type.current_schema == second
    assert first.schema == BLOCKS_SCHEMA
    assert [(error.field, error.code) for error in validate_equipment_properties(
        first.schema, {"available_loads": [5], "colour": "red"}
    )] == [("colour", "additionalProperties")]
    assert validate_equipment_properties(second.schema, {"available_loads": [2.5], "colour": "red"}) == []


def test_catalog_requires_authentication():
    response = APIClient().get(EQUIPMENT_TYPES_URL)

    assert response.status_code == 401


@pytest.mark.django_db
def test_lists_and_reads_the_catalog_with_its_properties_schema(athlete_client):
    dumbbells = EquipmentType.objects.get(slug="dumbbells")

    response = athlete_client.get(EQUIPMENT_TYPES_URL)

    assert response.status_code == 200
    assert [item["slug"] for item in response.json()] == [slug for slug, _name in SEEDED_TYPES]

    response = athlete_client.get(equipment_type_url(dumbbells))

    assert response.status_code == 200
    item = response.json()
    schema = item.pop("properties_schema")
    assert item == {
        "id": dumbbells.pk,
        "owner": None,
        "slug": "dumbbells",
        "name": "Mancuernas",
        "description": "Pares de mancuernas fijas o regulables.",
        "schema_version": 1,
        "created_at": timezone.localtime(dumbbells.created_at, CORDOBA).isoformat(),
        "updated_at": timezone.localtime(dumbbells.updated_at, CORDOBA).isoformat(),
    }
    assert schema["required"] == ["available_loads"]
    assert schema["additionalProperties"] is False
    assert schema["properties"]["available_loads"]["items"] == {
        "type": "number",
        "x-unit": "kg",
        "exclusiveMinimum": 0,
    }


@pytest.mark.django_db
def test_types_are_isolated_between_users(athlete, athlete_client):
    other = get_user_model().objects.create_user(
        username="other", password="Athlete passphrase 35!"
    )
    own = register_blocks(owner=athlete)
    foreign = register_equipment_type(
        slug="other-blocks",
        name="Bloques ajenos",
        schema=BLOCKS_SCHEMA,
        owner=other,
    )

    response = athlete_client.get(EQUIPMENT_TYPES_URL)

    assert response.status_code == 200
    slugs = [item["slug"] for item in response.json()]
    assert "blocks" in slugs
    assert "other-blocks" not in slugs
    assert athlete_client.get(equipment_type_url(own)).status_code == 200
    assert athlete_client.get(equipment_type_url(foreign)).status_code == 404


@pytest.mark.django_db
def test_names_follow_the_profile_language_with_spanish_fallback(athlete, athlete_client):
    AthleteProfile.objects.create(user=athlete, language=AthleteProfile.Language.ENGLISH)
    register_blocks()

    names = {item["slug"]: item["name"] for item in athlete_client.get(EQUIPMENT_TYPES_URL).json()}

    assert names["dumbbells"] == "Dumbbells"
    assert names["blocks"] == "Bloques de agarre"


@pytest.mark.django_db
def test_names_are_shown_in_spanish_without_english_content(athlete_client):
    names = {item["slug"]: item["name"] for item in athlete_client.get(EQUIPMENT_TYPES_URL).json()}

    assert names["dumbbells"] == "Mancuernas"
