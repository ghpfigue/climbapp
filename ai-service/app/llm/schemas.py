import json
import re
from collections.abc import Callable
from typing import Any

from pydantic import BaseModel

from .errors import UnsupportedCapabilityError
from .types import ModelSpec


FENCED_BLOCK = re.compile(r"```(?:json)?\s*\n(.*?)```", re.DOTALL | re.IGNORECASE)


def closed_schema(
    schema: type[BaseModel],
    transform: Callable[[type[BaseModel]], dict[str, Any]],
    spec: ModelSpec,
) -> dict[str, Any]:
    """Adapta el esquema con el SDK, para proveedores que solo aceptan objetos cerrados.

    Un campo como ``dict[str, int]`` se rechaza acá: el SDK de Anthropic lo convierte en un objeto
    sin propiedades y el modelo devolvería siempre un diccionario vacío, que valida sin error.
    """
    if _has_open_object(schema.model_json_schema()):
        raise UnsupportedCapabilityError(
            f"{schema.__name__} tiene objetos con claves libres, sin soporte nativo", spec=spec
        )
    try:
        return transform(schema)
    except (TypeError, ValueError) as error:
        raise UnsupportedCapabilityError(
            f"{schema.__name__} no se puede expresar en la salida nativa", spec=spec
        ) from error


def _has_open_object(node: Any) -> bool:
    if isinstance(node, list):
        return any(map(_has_open_object, node))
    if not isinstance(node, dict):
        return False
    if node.get("type") == "object" and node.get("additionalProperties"):
        return True
    return any(map(_has_open_object, node.values()))


def schema_instructions(schema: type[BaseModel]) -> str:
    return (
        "Respondé únicamente con un valor JSON válido que cumpla este JSON Schema, "
        "sin texto adicional ni bloques de código:\n"
        + json.dumps(schema.model_json_schema(), ensure_ascii=False)
    )


def extract_json(text: str) -> str:
    """Quita el bloque de código que algunos modelos agregan aunque se les pida solo JSON."""
    text = text.strip()
    if not text.startswith(("{", "[")) and (match := FENCED_BLOCK.search(text)):
        return match.group(1)
    return text
