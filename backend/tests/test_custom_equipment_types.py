import json

import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.profile.models import AthleteProfile
from apps.resources.catalog import create_custom_type
from apps.resources.models import EquipmentItem, EquipmentType, EquipmentTypeSchemaVersion, Location
from apps.resources.schemas import DRAFT, clean_custom_schema


TYPES_URL = "/api/equipment-types"
ITEMS_URL = "/api/equipment-items"
SCHEMA = {
    "properties": {
        "Peso": {"type": "number", "x-unit": "kg", "exclusiveMinimum": 0},
        "Color": {"type": "string", "maxLength": 20},
        "Bordes": {"type": "array", "items": {"type": "number", "x-unit": "m"}},
    },
    "required": ["Peso"],
}
pytestmark = pytest.mark.django_db


def create_user(username):
    return get_user_model().objects.create_user(username=username, password="Athlete passphrase 35!")


def client_for(user):
    client = APIClient()
    client.force_login(user)
    return client


@pytest.fixture
def athlete():
    return create_user("athlete")


@pytest.fixture
def other():
    return create_user("other")


@pytest.fixture
def client(athlete):
    return client_for(athlete)


@pytest.fixture
def home(athlete):
    return Location.objects.create(owner=athlete, name="Casa", type=Location.Type.HOME)


@pytest.fixture
def block(athlete):
    return create_custom_type(athlete, name="Bloque de madera", schema=clean_custom_schema(SCHEMA))


def type_url(equipment_type):
    return f"{TYPES_URL}/{equipment_type.pk}"


def create_item(client, location, equipment_type, properties):
    data = {"location": location.pk, "equipment_type": equipment_type.pk, "properties": properties}
    return client.post(ITEMS_URL, data, format="json")


def test_creating_a_type_requires_authentication():
    assert APIClient().post(TYPES_URL, {"name": "Bloque"}, format="json").status_code in {401, 403}


def test_a_custom_type_is_visible_only_to_its_owner(athlete, other, client):
    data = {
        "name": "Bloque de madera",
        "description": "Hecho en casa",
        "properties_schema": SCHEMA,
        "owner": other.pk,
        "slug": "hangboard",
    }

    response = client.post(TYPES_URL, data, format="json")

    assert response.status_code == 201, response.json()
    created = response.json()
    assert created["owner"] == athlete.pk
    assert created["slug"].startswith("custom-")
    assert (created["name"], created["description"]) == ("Bloque de madera", "Hecho en casa")
    assert created["schema_version"] == 1
    assert created["properties_schema"] == {
        "$schema": DRAFT,
        "type": "object",
        "additionalProperties": False,
        **SCHEMA,
    }

    url = f"{TYPES_URL}/{created['id']}"
    assert client.get(url).json() == created
    assert created in client.get(TYPES_URL).json()

    other_client = client_for(other)
    assert created["id"] not in [entry["id"] for entry in other_client.get(TYPES_URL).json()]
    assert other_client.get(url).status_code == 404
    assert other_client.patch(url, {"name": "Mío"}, format="json").status_code == 404
    assert other_client.delete(url).status_code == 404
    assert EquipmentType.objects.get(pk=created["id"]).name == "Bloque de madera"


def test_two_athletes_can_use_the_same_name(client, other):
    for each in (client, client_for(other)):
        assert each.post(TYPES_URL, {"name": "Bloque"}, format="json").status_code == 201


def test_properties_are_optional(client, home):
    response = client.post(TYPES_URL, {"name": "Rodillo"}, format="json")

    assert response.status_code == 201
    roller = EquipmentType.objects.get(pk=response.json()["id"])
    assert create_item(client, home, roller, {}).status_code == 201
    assert create_item(client, home, roller, {"Color": "rojo"}).status_code == 400


def test_items_validate_against_the_custom_schema(client, home, block):
    response = create_item(
        client,
        home,
        block,
        {"Peso": {"value": 500, "unit": "g"}, "Color": "rojo", "Bordes": [{"value": 20, "unit": "mm"}]},
    )

    assert response.status_code == 201, response.json()
    assert response.json()["properties"] == {"Peso": 0.5, "Color": "rojo", "Bordes": [0.02]}
    assert response.json()["properties_schema"] == block.current_schema.schema

    response = create_item(client, home, block, {"Color": 3, "Largo": 1})

    assert response.status_code == 400
    assert set(response.json()["properties"]) == {"Peso", "Color", "Largo"}


@pytest.mark.parametrize("text", ["a\x00b", "\ud800"])
def test_items_reject_text_that_cannot_be_stored(client, home, block, text):
    # json.dumps escapes the lone surrogate, which the test client cannot encode by itself.
    body = json.dumps(
        {"location": home.pk, "equipment_type": block.pk, "properties": {"Peso": 1, "Color": text}}
    )
    response = client.post(ITEMS_URL, body, content_type="application/json")

    assert response.status_code == 400
    assert set(response.json()["properties"]) == {"Color"}


def test_items_cannot_use_a_foreign_custom_type(other, block):
    foreign_home = Location.objects.create(owner=other, name="Ajena", type=Location.Type.HOME)

    response = create_item(client_for(other), foreign_home, block, {"Peso": 1})

    assert response.status_code == 400
    assert set(response.json()) == {"equipment_type"}


@pytest.mark.parametrize(
    ("schema", "message"),
    [
        (None, "JSON Schema object"),
        ([], "JSON Schema object"),
        ({"type": "array"}, "must define an object type"),
        ({"$schema": "https://example.com/schema"}, "$schema must be"),
        ({"additionalProperties": True}, "additionalProperties must be false"),
        ({"$ref": "https://example.com/schema"}, "unsupported keywords ['$ref']"),
        ({"properties": []}, "properties must be an object"),
        ({"required": ["Peso"]}, "undefined properties ['Peso']"),
        ({"required": "Peso"}, "Invalid JSON Schema"),
        ({"properties": {" ": {"type": "string"}}}, "Property names"),
        ({"properties": {"x" * 65: {"type": "string"}}}, "Property names"),
        ({"properties": {"a\x00": {"type": "string"}}}, "not allowed"),
        ({"properties": {str(n): {"type": "string"} for n in range(51)}}, "up to 50"),
        ({"properties": {"a": True}}, "properties.a: must be an object"),
        ({"properties": {"a": {}}}, "type must be one of"),
        ({"properties": {"a": {"type": ["string"]}}}, "type must be one of"),
        ({"properties": {"a": {"type": "object"}}}, "type must be one of"),
        ({"properties": {"a": {"type": "number"}}}, "must declare x-unit"),
        ({"properties": {"a": {"type": "number", "x-unit": "lb"}}}, "not a canonical"),
        ({"properties": {"a": {"type": "string", "pattern": "(a+)+$"}}}, "unsupported keywords ['pattern']"),
        ({"properties": {"a": {"type": "string", "enum": []}}}, "enum must list"),
        ({"properties": {"a": {"type": "string", "enum": [1]}}}, "enum must list"),
        ({"properties": {"a": {"type": "string", "title": "x" * 501}}}, "up to 500"),
        ({"properties": {"a": {"type": "string", "minLength": -1}}}, "Invalid JSON Schema"),
        ({"properties": {"a": {"type": "array"}}}, "must declare items"),
        (
            {"properties": {"a": {"type": "array", "items": {"type": "array", "items": {"type": "string"}}}}},
            "properties.a.items: type must be one of",
        ),
    ],
)
def test_rejects_unsupported_schemas(athlete, client, schema, message):
    response = client.post(TYPES_URL, {"name": "Inválido", "properties_schema": schema}, format="json")

    assert response.status_code == 400
    assert set(response.json()) == {"properties_schema"}
    assert message in response.json()["properties_schema"][0]
    assert not EquipmentType.objects.filter(owner=athlete).exists()


def test_rejects_infinite_limits(client):
    body = '{"name": "a", "properties_schema": {"properties": {"a": {"type": "integer", "minimum": 1e999}}}}'

    response = client.post(TYPES_URL, body, content_type="application/json")

    assert response.status_code == 400
    assert set(response.json()) == {"properties_schema"}


def test_changing_the_schema_publishes_a_version_and_keeps_existing_items(client, home, block):
    item = create_item(client, home, block, {"Peso": 1}).json()

    response = client.patch(type_url(block), {"name": "Bloque", "properties_schema": SCHEMA}, format="json")

    assert response.status_code == 200
    assert (response.json()["name"], response.json()["schema_version"]) == ("Bloque", 1)

    changed = {"properties": {"Largo": {"type": "number", "x-unit": "m"}}}
    response = client.patch(type_url(block), {"properties_schema": changed}, format="json")

    assert response.status_code == 200
    assert response.json()["schema_version"] == 2
    assert set(response.json()["properties_schema"]["properties"]) == {"Largo"}
    assert client.get(f"{ITEMS_URL}/{item['id']}").json() == item
    assert create_item(client, home, block, {"Peso": 1}).status_code == 400
    assert create_item(client, home, block, {"Largo": 1}).status_code == 201


def test_catalog_types_are_read_only(client):
    hangboard = EquipmentType.objects.get(slug="hangboard")

    assert client.patch(type_url(hangboard), {"name": "Mío"}, format="json").status_code == 404
    assert client.delete(type_url(hangboard)).status_code == 404

    hangboard.refresh_from_db()
    assert hangboard.name == "Hangboard"


def test_custom_names_are_kept_in_english(athlete, client, block):
    AthleteProfile.objects.create(user=athlete, language=AthleteProfile.Language.ENGLISH)

    assert client.get(type_url(block)).json()["name"] == "Bloque de madera"


def test_a_type_is_deleted_only_when_no_item_uses_it(client, home, block):
    item = create_item(client, home, block, {"Peso": 1}).json()

    response = client.delete(type_url(block))

    assert response.status_code == 409
    assert response.json()["detail"]
    assert EquipmentType.objects.filter(pk=block.pk).exists()

    client.delete(f"{ITEMS_URL}/{item['id']}")

    assert client.delete(type_url(block)).status_code == 204
    assert not EquipmentTypeSchemaVersion.objects.filter(equipment_type=block.pk).exists()


def test_deleting_the_account_removes_its_types_and_inventory(athlete, client, home, block):
    assert create_item(client, home, block, {"Peso": 1}).status_code == 201

    athlete.delete()

    assert not EquipmentItem.objects.exists()
    assert not EquipmentType.objects.filter(pk=block.pk).exists()
    assert EquipmentType.objects.filter(owner=None).exists()
