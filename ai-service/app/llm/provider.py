from abc import ABC, abstractmethod
from collections.abc import Iterator
from contextlib import contextmanager

from pydantic import BaseModel, ValidationError

from .errors import (
    InvalidOutputError,
    ModelRefusalError,
    OutputTruncatedError,
    UnsupportedCapabilityError,
)
from .schemas import extract_json, schema_instructions
from .types import (
    AssistantMessage,
    Capabilities,
    FinishReason,
    GenerationRequest,
    GenerationResult,
    ModelSpec,
    ProviderName,
    ProviderState,
    StructuredOutput,
    StructuredResult,
    ToolCall,
    Usage,
)


class LLMProvider(ABC):
    """Un modelo configurado, listo para usar.

    Esta clase resuelve lo común: control de capacidades, fallback y validación de la salida
    estructurada. Cada adaptador implementa ``_complete`` y solo traduce solicitud, respuesta y
    errores. Todo fallo esperable sale como ``LLMError``.
    """

    name: ProviderName

    def __init__(self, spec: ModelSpec):
        if spec.provider != self.name:
            raise ValueError(f"{type(self).__name__} no atiende modelos de {spec.provider}")
        self.spec = spec

    @property
    def capabilities(self) -> Capabilities:
        return self.spec.capabilities

    async def generate(self, request: GenerationRequest) -> GenerationResult:
        """Genera texto o pedidos de herramientas."""
        self._check_tools(request)
        return await self._complete(self._limited(request), native_schema=None, allow_tools=True)

    async def generate_structured[T: BaseModel](
        self, request: GenerationRequest, schema: type[T]
    ) -> StructuredResult[T]:
        """Genera una instancia validada de ``schema`` o lanza un ``LLMError``.

        Produce siempre la respuesta final: las herramientas de ``request`` acompañan al historial,
        pero el modelo no puede llamarlas.
        """
        self._check_tools(request)
        request = self._limited(request)
        mode = self.capabilities.structured_output
        if mode is StructuredOutput.UNSUPPORTED:
            raise UnsupportedCapabilityError("el modelo no admite salida estructurada", spec=self.spec)
        if mode is StructuredOutput.PROMPT:
            system = "\n\n".join(filter(None, (request.system, schema_instructions(schema))))
            request = request.model_copy(update={"system": system})

        native_schema = schema if mode is StructuredOutput.NATIVE else None
        result = await self._complete(request, native_schema=native_schema, allow_tools=False)
        if result.finish_reason is FinishReason.LENGTH:
            raise OutputTruncatedError(
                "la salida se cortó por el límite de tokens", spec=self.spec, usage=result.usage
            )

        text = result.message.content
        try:
            output = schema.model_validate_json(
                extract_json(text) if mode is StructuredOutput.PROMPT else text
            )
        except ValidationError as error:
            # Sin encadenar la causa: su texto incluye los valores generados.
            raise InvalidOutputError(
                f"la salida no cumple el esquema {schema.__name__}",
                spec=self.spec,
                usage=result.usage,
                issues=InvalidOutputError.issues_from(error),
            ) from None
        return StructuredResult(output=output, generation=result)

    async def aclose(self) -> None:
        """Libera las conexiones del cliente."""

    @abstractmethod
    async def _complete(
        self,
        request: GenerationRequest,
        *,
        native_schema: type[BaseModel] | None,
        allow_tools: bool,
    ) -> GenerationResult:
        """Hace una llamada al proveedor y traduce su resultado y sus errores."""

    def _check_tools(self, request: GenerationRequest) -> None:
        if request.tools and not self.capabilities.tool_calling:
            raise UnsupportedCapabilityError("el modelo no admite herramientas", spec=self.spec)

    def _limited(self, request: GenerationRequest) -> GenerationRequest:
        limit = min(request.max_output_tokens, self.capabilities.max_output_tokens)
        return request.model_copy(update={"max_output_tokens": limit})

    # Ayudas para los adaptadores

    @contextmanager
    def _reading_response(self) -> Iterator[None]:
        """Convierte en error tipado una respuesta que no tiene la forma del SDK."""
        try:
            yield
        except (AttributeError, KeyError, TypeError, ValueError):
            raise InvalidOutputError(
                "el proveedor devolvió una respuesta mal formada", spec=self.spec
            ) from None

    def _replayable(self, message: AssistantMessage) -> tuple[dict, ...] | None:
        """El turno en formato nativo, si lo produjo este mismo modelo."""
        state = message.provider_state
        if state and (state.provider, state.model) == (self.name, self.spec.model):
            return state.items
        return None

    def _refusal(self, usage: Usage | None) -> ModelRefusalError:
        return ModelRefusalError("el modelo rechazó la solicitud", spec=self.spec, usage=usage)

    def _unexpected(self, reason: object, usage: Usage | None) -> InvalidOutputError:
        return InvalidOutputError(
            f"la generación terminó de forma inesperada ({reason})", spec=self.spec, usage=usage
        )

    def _result(
        self,
        *,
        model: str,
        text: str,
        tool_calls: tuple[ToolCall, ...] = (),
        truncated: bool = False,
        usage: Usage | None,
        state: tuple[dict, ...] = (),
    ) -> GenerationResult:
        if truncated:
            # Una llamada cortada puede traer argumentos incompletos: no se ejecuta ni se reenvía.
            tool_calls, state, finish_reason = (), (), FinishReason.LENGTH
        elif tool_calls:
            finish_reason = FinishReason.TOOL_CALLS
        else:
            finish_reason = FinishReason.STOP
        provider_state = None
        if state:
            provider_state = ProviderState(
                provider=self.name, model=self.spec.model, items=state
            )
        return GenerationResult(
            provider=self.name,
            model=model,
            message=AssistantMessage(
                content=text, tool_calls=tool_calls, provider_state=provider_state
            ),
            finish_reason=finish_reason,
            usage=usage,
        )
