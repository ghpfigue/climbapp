"""Common equipment types, defined as data so new types need no migrations."""

from typing import TypedDict
from uuid import uuid4

from django.contrib.auth.models import AbstractUser
from django.db import transaction
from django.db.models import Max
from shared_kernel.measurements import Unit

from .models import EquipmentType, EquipmentTypeSchemaVersion
from .schemas import DRAFT, UNIT_KEYWORD, validate_equipment_schema

_MOUNTING = ("wall", "doorway", "ceiling", "rack", "freestanding")
_GRIPS = ("jug", "sloper", "crimp", "pinch", "pocket", "mono")


class Definition(TypedDict):
    slug: str
    name: str
    name_en: str
    description: str
    description_en: str
    schema: dict


def _quantity(unit: Unit, **keywords: object) -> dict:
    return {"type": "number", UNIT_KEYWORD: unit.value, **keywords}


def _choice(*values: str, **keywords: object) -> dict:
    return {"type": "string", "enum": list(values), **keywords}


def _set_of(item: dict, **keywords: object) -> dict:
    return {"type": "array", "items": item, "uniqueItems": True, **keywords}


def _loads(description: str) -> dict:
    return _set_of(_quantity(Unit.KILOGRAM, exclusiveMinimum=0), description=description)


def _depths(description: str) -> dict:
    return _set_of(_quantity(Unit.METER, exclusiveMinimum=0), description=description)


def _angles(description: str) -> dict:
    return _set_of(_quantity(Unit.DEGREE, minimum=0, maximum=90), description=description)


def _schema(required: list[str] | None = None, **properties: dict) -> dict:
    return {
        "$schema": DRAFT,
        "type": "object",
        "additionalProperties": False,
        "required": required or [],
        "properties": properties,
    }


CATALOG: list[Definition] = [
    {
        "slug": "dumbbells",
        "name": "Mancuernas",
        "name_en": "Dumbbells",
        "description": "Pares de mancuernas fijas o regulables.",
        "description_en": "Fixed or adjustable dumbbell pairs.",
        "schema": _schema(
            ["available_loads"],
            available_loads=_loads("Carga de cada mancuerna disponible."),
            is_adjustable={"type": "boolean", "description": "Indica si la carga se regula en una sola mancuerna."},
            load_step=_quantity(Unit.KILOGRAM, exclusiveMinimum=0, description="Incremento entre cargas consecutivas."),
            min_load=_quantity(Unit.KILOGRAM, exclusiveMinimum=0, description="Carga mínima de la mancuerna regulable."),
            max_load=_quantity(Unit.KILOGRAM, exclusiveMinimum=0, description="Carga máxima de la mancuerna regulable."),
        ),
    },
    {
        "slug": "barbell_and_plates",
        "name": "Barra y discos",
        "name_en": "Barbell and plates",
        "description": "Barra larga con discos intercambiables.",
        "description_en": "Long bar with interchangeable plates.",
        "schema": _schema(
            ["available_plates"],
            bar_weight=_quantity(Unit.KILOGRAM, exclusiveMinimum=0, description="Peso de la barra sin discos."),
            available_plates=_loads("Carga de cada disco disponible."),
            max_load=_quantity(Unit.KILOGRAM, exclusiveMinimum=0, description="Carga total máxima admisible."),
        ),
    },
    {
        "slug": "resistance_bands",
        "name": "Bandas de resistencia",
        "name_en": "Resistance bands",
        "description": "Bandas elásticas con distintos niveles de resistencia.",
        "description_en": "Elastic bands with different resistance levels.",
        "schema": _schema(
            ["resistance_levels"],
            resistance_levels=_set_of(
                _choice("extra_light", "light", "medium", "heavy", "extra_heavy"),
                description="Niveles de resistencia disponibles, de menor a mayor.",
            ),
        ),
    },
    {
        "slug": "pull_up_bar",
        "name": "Barra de dominadas",
        "name_en": "Pull-up bar",
        "description": "Barra fija o regulable para colgarse y hacer dominadas.",
        "description_en": "Fixed or adjustable bar for hanging and pull-ups.",
        "schema": _schema(
            mounting=_choice(*_MOUNTING, description="Forma de fijación."),
            grip_diameter=_quantity(Unit.METER, exclusiveMinimum=0, description="Diámetro de la barra."),
            max_load=_quantity(Unit.KILOGRAM, exclusiveMinimum=0, description="Carga máxima admitida."),
        ),
    },
    {
        "slug": "hangboard",
        "name": "Hangboard",
        "name_en": "Hangboard",
        "description": "Tabla de entrenamiento de agarre con regletas de distintos tamaños.",
        "description_en": "Training board with holds of different sizes.",
        "schema": _schema(
            ["hold_depths"],
            hold_depths=_depths("Profundidad de cada regleta."),
            grip_types=_set_of(_choice(*_GRIPS), description="Agarres disponibles."),
            mounting=_choice(*_MOUNTING, description="Forma de fijación."),
        ),
    },
    {
        "slug": "campus_board",
        "name": "Campus board",
        "name_en": "Campus board",
        "description": "Tablero con peldaños para entrenar sin pies.",
        "description_en": "Board with rungs for footless training.",
        "schema": _schema(
            ["rung_depths"],
            rung_depths=_depths("Profundidad de cada peldaño."),
            rung_spacing=_quantity(Unit.METER, exclusiveMinimum=0, description="Separación entre peldaños."),
        ),
    },
    {
        "slug": "kettlebells",
        "name": "Kettlebells",
        "name_en": "Kettlebells",
        "description": "Pesa de fundición con asa.",
        "description_en": "Cast iron weights with a handle.",
        "schema": _schema(
            ["available_loads"],
            available_loads=_loads("Carga de cada kettlebell disponible."),
        ),
    },
    {
        "slug": "rings",
        "name": "Anillas",
        "name_en": "Gymnastic rings",
        "description": "Anillas gimnásticas colgantes.",
        "description_en": "Hanging gymnastic rings.",
        "schema": _schema(
            ring_diameter=_quantity(Unit.METER, exclusiveMinimum=0, description="Diámetro interior de cada anilla."),
            strap_length=_quantity(Unit.METER, exclusiveMinimum=0, description="Longitud de las correas."),
            mounting=_choice(*_MOUNTING, description="Forma de fijación."),
        ),
    },
    {
        "slug": "suspension_trainer",
        "name": "TRX (entrenador de suspensión)",
        "name_en": "TRX (suspension trainer)",
        "description": "Entrenador de suspensión con correas y asas.",
        "description_en": "Suspension trainer with straps and handles.",
        "schema": _schema(
            mounting=_choice(*_MOUNTING, description="Forma de fijación."),
        ),
    },
    {
        "slug": "bench",
        "name": "Banco de entrenamiento",
        "name_en": "Training bench",
        "description": "Banco plano o regulable para ejercicios con carga.",
        "description_en": "Flat or adjustable bench for loaded exercises.",
        "schema": _schema(
            ["is_adjustable"],
            is_adjustable={"type": "boolean", "description": "Indica si el respaldo se puede regular."},
            incline_angles=_angles("Cada inclinación del respaldo."),
            max_load=_quantity(Unit.KILOGRAM, exclusiveMinimum=0, description="Carga máxima admisible."),
        ),
    },
    {
        "slug": "wall_bars",
        "name": "Espalderas",
        "name_en": "Wall bars",
        "description": "Escalera vertical de travesaños montada en pared.",
        "description_en": "Wall-mounted ladder of horizontal bars.",
        "schema": _schema(
            ["bar_count"],
            bar_count={"type": "integer", "minimum": 1, "description": "Cantidad de travesaños."},
            height=_quantity(Unit.METER, exclusiveMinimum=0, description="Altura total."),
            width=_quantity(Unit.METER, exclusiveMinimum=0, description="Ancho total."),
            bar_spacing=_quantity(Unit.METER, exclusiveMinimum=0, description="Separación entre travesaños."),
        ),
    },
    {
        "slug": "climbing_wall",
        "name": "Muro de escalada",
        "name_en": "Climbing wall",
        "description": "Muro o tabla de escalada con agarres instalados.",
        "description_en": "Climbing wall or board with holds.",
        "schema": _schema(
            ["angles"],
            angles=_angles("Cada inclinación del muro."),
            hold_depths=_depths("Profundidad de las regletas instaladas."),
            grip_types=_set_of(_choice(*_GRIPS), description="Agarres instalados."),
            height=_quantity(Unit.METER, exclusiveMinimum=0, description="Altura del muro."),
            width=_quantity(Unit.METER, exclusiveMinimum=0, description="Ancho del muro."),
        ),
    },
    {
        "slug": "machines",
        "name": "Máquinas y poleas",
        "name_en": "Machines and cables",
        "description": "Máquinas de resistencia selectorizada, poleas y racks guiados.",
        "description_en": "Selectorized machines, cables and guided racks.",
        "schema": _schema(
            ["machine_types"],
            machine_types=_set_of(
                _choice(
                    "cable",
                    "lat_pulldown",
                    "row",
                    "chest_press",
                    "leg_press",
                    "leg_extension",
                    "leg_curl",
                    "smith",
                    "multi_gym",
                ),
                description="Tipo de cada máquina disponible.",
            ),
            min_load=_quantity(Unit.KILOGRAM, minimum=0, description="Carga mínima de la pila."),
            max_load=_quantity(Unit.KILOGRAM, exclusiveMinimum=0, description="Carga máxima de la pila."),
            load_step=_quantity(Unit.KILOGRAM, exclusiveMinimum=0, description="Incremento entre cargas consecutivas."),
        ),
    },
]


def load_catalog() -> int:
    """Create the common types that are missing and return how many were created."""
    before = EquipmentType.objects.count()
    for definition in CATALOG:
        register_equipment_type(**definition)
    return EquipmentType.objects.count() - before


def register_equipment_type(
    *,
    slug: str,
    name: str,
    schema: dict,
    name_en: str = "",
    description: str = "",
    description_en: str = "",
    owner: AbstractUser | None = None,
) -> EquipmentType:
    """Create a type with the first version of its properties schema, or return the existing one."""
    validate_equipment_schema(schema)
    with transaction.atomic():
        equipment_type, created = EquipmentType.objects.get_or_create(
            slug=slug,
            defaults={
                "name": name,
                "name_en": name_en,
                "description": description,
                "description_en": description_en,
                "owner": owner,
            },
        )
        if created:
            add_schema_version(equipment_type, schema)
    return equipment_type


def create_custom_type(owner: AbstractUser, *, name: str, description: str = "", schema: dict) -> EquipmentType:
    """Create an athlete's own type under a generated slug, so names never clash or leak between athletes."""
    return register_equipment_type(
        slug=f"custom-{uuid4().hex}", name=name, description=description, schema=schema, owner=owner
    )


def add_schema_version(equipment_type: EquipmentType, schema: dict) -> EquipmentTypeSchemaVersion:
    """Publish a new immutable schema version and make it the type's current one."""
    validate_equipment_schema(schema)
    with transaction.atomic():
        # Serialize concurrent publications, which would otherwise pick the same number.
        EquipmentType.objects.select_for_update().get(pk=equipment_type.pk)
        last_number = equipment_type.schema_versions.aggregate(Max("number"))["number__max"] or 0
        version = EquipmentTypeSchemaVersion.objects.create(
            equipment_type=equipment_type,
            number=last_number + 1,
            schema=schema,
        )
        equipment_type.current_schema = version
        equipment_type.save(update_fields=["current_schema", "updated_at"])
    return version
