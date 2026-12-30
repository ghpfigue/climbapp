from collections.abc import Iterable

from pydantic import BaseModel

from .errors import LLMError
from .provider import LLMProvider
from .types import (
    Capabilities,
    GenerationRequest,
    GenerationResult,
    ModelSpec,
    ProviderName,
    StructuredOutput,
    ToolCall,
    Usage,
)


class FakeReply(BaseModel):
    text: str = ""
    tool_calls: tuple[ToolCall, ...] = ()
    truncated: bool = False
    usage: Usage | None = Usage(input_tokens=10, output_tokens=5)


FAKE_CAPABILITIES = Capabilities(
    tool_calling=True,
    structured_output=StructuredOutput.NATIVE,
    context_window=100_000,
    max_output_tokens=16_000,
)


class FakeProvider(LLMProvider):
    """Proveedor determinístico para pruebas: devuelve el guion en orden, sin red.

    Reutiliza el control de capacidades y la validación reales de ``LLMProvider``. Una clase
    de ``LLMError`` en el guion simula ese fallo. ``requests`` conserva lo que habría recibido el proveedor.
    """

    name = ProviderName.FAKE

    def __init__(
        self,
        script: Iterable[str | FakeReply | type[LLMError]],
        *,
        model: str = "fake-model",
        capabilities: Capabilities = FAKE_CAPABILITIES,
    ):
        super().__init__(
            ModelSpec(provider=ProviderName.FAKE, model=model, capabilities=capabilities)
        )
        self._script = iter(script)
        self.requests: list[GenerationRequest] = []

    async def _complete(
        self,
        request: GenerationRequest,
        *,
        native_schema: type[BaseModel] | None,
        allow_tools: bool,
    ) -> GenerationResult:
        self.requests.append(request)
        try:
            reply = next(self._script)
        except StopIteration:
            raise AssertionError("FakeProvider recibió más llamadas que las del guion") from None
        if isinstance(reply, type):
            raise reply("error del guion", spec=self.spec)
        if isinstance(reply, str):
            reply = FakeReply(text=reply)
        return self._result(
            model=self.spec.model,
            text=reply.text,
            tool_calls=reply.tool_calls if allow_tools else (),
            truncated=reply.truncated,
            usage=reply.usage,
        )
