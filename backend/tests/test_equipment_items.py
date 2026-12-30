import pytest
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient

from apps.resources.catalog import add_schema_version, register_equipment_type
from apps.resources.models import EquipmentItem, EquipmentType, Location


ITEMS_URL = "/api/equipment-items"
PASSWORD = "Athlete passphrase 35!"
pytestmark = pytest.mark.django_db


@pytest.fixture
def athlete():
    return get_user_model().objects.create_user(username="athlete", password=PASSWORD)


@pytest.fixture
def other():
    return get_user_model().objects.create_user(username="other", password=PASSWORD)


@pytest.fixture
def athlete_client(athlete):
    client = APIClient()
    client.force_login(athlete)
    return client


@pytest.fixture
def home(athlete):
    return Location.objects.create(owner=athlete, name="Casa", type=Location.Type.HOME)


@pytest.fixture
def hangboard():
    return EquipmentType.objects.get(slug="hangboard")


def item_url(item):
    return f"{ITEMS_URL}/{item.pk}"


def millimeters(*values):
    return [{"value": value, "unit": "mm"} for value in values]


def create_item(location, equipment_type, **properties):
    return EquipmentItem.objects.create(
        owner=location.owner,
        location=location,
        equipment_type=equipment_type,
        schema_version=equipment_type.current_schema,
        properties=properties,
    )


def add_colour(equipment_type, **keywords):
    schema = equipment_type.current_schema.schema
    properties = {**schema["properties"], "colour": {"type": "string"}}
    return add_schema_version(equipment_type, {**schema, "properties": properties, **keywords})


def test_requires_authentication():
    assert APIClient().get(ITEMS_URL).status_code == 401


def test_saves_a_hangboard_validated_against_its_type_schema(athlete, athlete_client, home, hangboard):
    response = athlete_client.post(
        ITEMS_URL,
        {
            "location": home.pk,
            "equipment_type": hangboard.pk,
            "name": "Tabla del pasillo",
            "properties": {"hold_depths": millimeters(10, 15, 20), "grip_types": ["crimp"]},
        },
        format="json",
    )

    assert response.status_code == 201, response.json()
    item = EquipmentItem.objects.get(pk=response.json()["id"])
    assert (item.owner, item.location, item.equipment_type) == (athlete, home, hangboard)
    assert item.schema_version == hangboard.current_schema
    assert item.properties == {"hold_depths": [0.01, 0.015, 0.02], "grip_types": ["crimp"]}
    assert response.json()["properties"] == item.properties
    assert response.json()["schema_version"] == 1
    assert response.json()["properties_schema"] == hangboard.current_schema.schema


@pytest.mark.parametrize(
    ("slug", "properties", "expected"),
    [
        ("hangboard", {"hold_depths": [0.01, 0.0150000001]}, {"hold_depths": [0.01, 0.015]}),
        ("dumbbells", {"available_loads": [5.0, 7.5]}, {"available_loads": [5, 7.5]}),
        (
            "dumbbells",
            {"available_loads": [{"value": 10, "unit": "lb"}], "load_step": {"value": 500, "unit": "g"}},
            {"available_loads": [4.535924], "load_step": 0.5},
        ),
        ("suspension_trainer", None, {}),
    ],
)
def test_stores_quantities_in_canonical_units(athlete_client, home, slug, properties, expected):
    data = {"location": home.pk, "equipment_type": EquipmentType.objects.get(slug=slug).pk}
    if properties is not None:
        data["properties"] = properties

    response = athlete_client.post(ITEMS_URL, data, format="json")

    assert response.status_code == 201, response.json()
    assert response.json()["properties"] == expected


@pytest.mark.parametrize(
    ("properties", "fields"),
    [
        ({}, {"hold_depths"}),
        ({"hold_depths": [-0.01]}, {"hold_depths"}),
        ({"hold_depths": ["10"]}, {"hold_depths"}),
        ({"hold_depths": [True]}, {"hold_depths"}),
        ({"hold_depths": millimeters(10) + [0.01]}, {"hold_depths"}),
        ({"hold_depths": millimeters(0.0001)}, {"hold_depths"}),
        ({"hold_depths": [{"value": 10, "unit": "kg"}]}, {"hold_depths"}),
        ({"hold_depths": [{"value": 10, "unit": "inch"}]}, {"hold_depths"}),
        ({"hold_depths": [{"value": "10", "unit": "mm"}]}, {"hold_depths"}),
        ({"hold_depths": [{"value": 10}]}, {"hold_depths"}),
        (
            {"hold_depths": [{"value": 10, "unit": "kg"}], "grip_types": ["toe"], "colour": "red"},
            {"hold_depths", "grip_types", "colour"},
        ),
    ],
)
def test_rejects_invalid_properties_by_field(athlete_client, home, hangboard, properties, fields):
    response = athlete_client.post(
        ITEMS_URL,
        {"location": home.pk, "equipment_type": hangboard.pk, "properties": properties},
        format="json",
    )

    assert response.status_code == 400
    errors = response.json()
    assert set(errors) == {"properties"}
    assert set(errors["properties"]) == fields
    assert all(len(messages) == 1 and messages[0] for messages in errors["properties"].values())
    assert not EquipmentItem.objects.exists()


def test_rejects_an_infinite_quantity(athlete_client, home, hangboard):
    body = (
        f'{{"location": {home.pk}, "equipment_type": {hangboard.pk}, "properties": {{"hold_depths": [1e999]}}}}'
    )

    response = athlete_client.post(ITEMS_URL, body, content_type="application/json")

    assert response.status_code == 400
    assert response.json() == {"properties": {"hold_depths": ["Enter a finite number."]}}


def test_rejects_foreign_or_archived_references(athlete, other, athlete_client, home, hangboard):
    foreign_home = Location.objects.create(owner=other, name="Ajena", type=Location.Type.HOME)
    archived = Location.objects.create(owner=athlete, name="Vieja", type=Location.Type.HOME, is_archived=True)
    foreign_type = register_equipment_type(
        slug="foreign", name="Ajeno", schema=hangboard.current_schema.schema, owner=other
    )
    valid = {
        "location": home.pk,
        "equipment_type": hangboard.pk,
        "properties": {"hold_depths": [0.01]},
    }

    for field, reference in [
        ("location", foreign_home),
        ("location", archived),
        ("equipment_type", foreign_type),
    ]:
        response = athlete_client.post(ITEMS_URL, {**valid, field: reference.pk}, format="json")
        assert response.status_code == 400
        assert set(response.json()) == {field}


def test_lists_the_inventory_of_a_location(athlete, other, athlete_client, home, hangboard):
    gym = Location.objects.create(owner=athlete, name="Gimnasio", type=Location.Type.GYM)
    foreign_home = Location.objects.create(owner=other, name="Ajena", type=Location.Type.HOME)
    item = create_item(home, hangboard, hold_depths=[0.01, 0.02])
    gym_item = create_item(gym, hangboard, hold_depths=[0.03])
    create_item(foreign_home, hangboard, hold_depths=[0.04])

    def listed(**filters):
        response = athlete_client.get(ITEMS_URL, filters)
        assert response.status_code == 200
        return [(entry["id"], entry["properties"]) for entry in response.json()]

    assert listed(location=home.pk) == [(item.pk, {"hold_depths": [0.01, 0.02]})]
    assert [pk for pk, _ in listed()] == [item.pk, gym_item.pk]
    assert listed(location=foreign_home.pk) == []
    response = athlete_client.get(ITEMS_URL, {"location": "casa"})
    assert response.status_code == 400
    assert set(response.json()) == {"location"}


def test_items_are_isolated_between_athletes(athlete, other, home, hangboard, assert_owner_isolation):
    foreign_home = Location.objects.create(owner=other, name="Ajena", type=Location.Type.HOME)
    own = create_item(home, hangboard, hold_depths=[0.01])
    foreign = create_item(foreign_home, hangboard, hold_depths=[0.02])

    assert_owner_isolation(
        own=own,
        foreign=foreign,
        list_url=ITEMS_URL,
        own_url=item_url(own),
        foreign_url=item_url(foreign),
        changes={"name": "Cambiado"},
    )


def test_updating_properties_adopts_the_current_schema(athlete_client, home, hangboard):
    item = create_item(home, hangboard, hold_depths=[0.01])
    current = add_colour(hangboard, required=["hold_depths", "colour"])

    response = athlete_client.patch(item_url(item), {"name": "Renombrada"}, format="json")

    assert response.status_code == 200
    assert response.json()["schema_version"] == 1

    response = athlete_client.patch(item_url(item), {"properties": {"hold_depths": [0.02]}}, format="json")

    assert response.status_code == 400
    assert set(response.json()["properties"]) == {"colour"}

    properties = {"hold_depths": millimeters(20), "colour": "red"}
    response = athlete_client.patch(item_url(item), {"properties": properties}, format="json")

    assert response.status_code == 200
    item.refresh_from_db()
    assert item.schema_version == current
    assert item.properties == {"hold_depths": [0.02], "colour": "red"}


def test_changing_the_type_validates_the_stored_properties(athlete_client, home, hangboard):
    item = create_item(home, hangboard, hold_depths=[0.01])
    campus_board = EquipmentType.objects.get(slug="campus_board")

    response = athlete_client.patch(item_url(item), {"equipment_type": campus_board.pk}, format="json")

    assert response.status_code == 400
    assert set(response.json()["properties"]) == {"hold_depths", "rung_depths"}


def test_deleting_a_location_with_equipment_archives_it(athlete_client, home, hangboard):
    item = create_item(home, hangboard, hold_depths=[0.01])

    assert athlete_client.delete(f"/api/locations/{home.pk}").status_code == 204

    home.refresh_from_db()
    assert home.is_archived is True
    assert athlete_client.get(ITEMS_URL, {"location": home.pk}).json()[0]["id"] == item.pk

    assert athlete_client.delete(item_url(item)).status_code == 204
    assert not EquipmentItem.objects.exists()


def test_deleting_the_account_removes_its_inventory(athlete, home, hangboard):
    create_item(home, hangboard, hold_depths=[0.01])

    athlete.delete()

    assert not EquipmentItem.objects.exists()
    assert not Location.objects.exists()
