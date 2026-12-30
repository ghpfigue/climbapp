"""Contrato común de la capa LLM, independiente del proveedor."""

from enum import StrEnum
from typing import Annotated, Any, Literal

from pydantic import BaseModel, ConfigDict, Field, PositiveInt


class ProviderName(StrEnum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    OLLAMA = "ollama"
    FAKE = "fake"


class StructuredOutput(StrEnum):
    """Cómo obtiene el modelo una salida que cumpla un esquema."""

    NATIVE = "native"  # El proveedor restringe la generación al esquema.
    PROMPT = "prompt"  # Fallback: el esquema va en las instrucciones.
    UNSUPPORTED = "unsupported"  # Se informa la incapacidad con un error.


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Capabilities(_Frozen):
    tool_calling: bool
    structured_output: StructuredOutput
    context_window: PositiveInt
    max_output_tokens: PositiveInt


class ModelSpec(_Frozen):
    """Un modelo de un proveedor y las capacidades que se le declaran por configuración."""

    provider: ProviderName
    model: str = Field(min_length=1)
    capabilities: Capabilities


class ToolDefinition(_Frozen):
    name: str = Field(pattern=r"^[A-Za-z0-9_-]{1,64}$")
    description: str
    input_schema: type[BaseModel]


class ToolCall(_Frozen):
    """Llamada pedida por el modelo. ``arguments`` llega sin validar contra el esquema."""

    id: str
    name: str
    arguments: dict[str, Any]


class ProviderState(_Frozen):
    """Turno del asistente en el formato del proveedor (p. ej. razonamiento cifrado).

    Es opaco: solo lo lee el adaptador del mismo proveedor y modelo que lo produjo.
    """

    provider: ProviderName
    model: str
    items: tuple[dict[str, Any], ...]


class UserMessage(_Frozen):
    role: Literal["user"] = "user"
    content: str


class AssistantMessage(_Frozen):
    role: Literal["assistant"] = "assistant"
    content: str = ""
    tool_calls: tuple[ToolCall, ...] = ()
    provider_state: ProviderState | None = None


class ToolResultMessage(_Frozen):
    role: Literal["tool"] = "tool"
    tool_call_id: str
    tool_name: str
    content: str
    is_error: bool = False


Message = Annotated[
    UserMessage | AssistantMessage | ToolResultMessage, Field(discriminator="role")
]


class GenerationRequest(_Frozen):
    messages: tuple[Message, ...] = Field(min_length=1)
    system: str | None = None
    tools: tuple[ToolDefinition, ...] = ()
    # Techo de salida, razonamiento incluido. Se recorta al máximo del modelo.
    max_output_tokens: PositiveInt = 16_000


class Usage(_Frozen):
    """Tokens informados por el proveedor. ``input_tokens`` incluye los leídos y escritos en caché."""

    input_tokens: int
    output_tokens: int
    cache_read_tokens: int = 0
    cache_write_tokens: int = 0


class FinishReason(StrEnum):
    STOP = "stop"
    TOOL_CALLS = "tool_calls"
    LENGTH = "length"


class GenerationResult(_Frozen):
    provider: ProviderName
    model: str  # El que informó el proveedor; puede ser más específico que el pedido.
    message: AssistantMessage  # Se agrega tal cual al historial para continuar la conversación.
    finish_reason: FinishReason
    usage: Usage | None


class StructuredResult[T: BaseModel](_Frozen):
    output: T
    generation: GenerationResult
