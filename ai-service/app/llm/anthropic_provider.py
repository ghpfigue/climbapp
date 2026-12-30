from typing import Any

import anthropic
from anthropic import AsyncAnthropic
from pydantic import BaseModel

from .errors import (
    LLMError,
    ProviderTimeoutError,
    ProviderUnavailableError,
    error_type_for_status,
)
from .provider import LLMProvider
from .schemas import closed_schema
from .types import (
    AssistantMessage,
    GenerationRequest,
    GenerationResult,
    ModelSpec,
    ProviderName,
    ToolCall,
    ToolResultMessage,
    Usage,
)


class AnthropicProvider(LLMProvider):
    name = ProviderName.ANTHROPIC

    def __init__(self, spec: ModelSpec, client: AsyncAnthropic):
        super().__init__(spec)
        self._client = client

    async def aclose(self) -> None:
        await self._client.close()

    async def _complete(
        self,
        request: GenerationRequest,
        *,
        native_schema: type[BaseModel] | None,
        allow_tools: bool,
    ) -> GenerationResult:
        params: dict[str, Any] = {}
        if request.system:
            params["system"] = request.system
        if request.tools:
            params["tools"] = [
                {
                    "name": tool.name,
                    "description": tool.description,
                    "input_schema": tool.input_schema.model_json_schema(),
                }
                for tool in request.tools
            ]
            params["tool_choice"] = {"type": "auto" if allow_tools else "none"}
        if native_schema:
            schema = closed_schema(native_schema, anthropic.transform_schema, self.spec)
            params["output_config"] = {"format": {"type": "json_schema", "schema": schema}}

        messages = self._messages(request)
        with self._reading_response():
            try:
                response = await self._client.messages.create(
                    model=self.spec.model,
                    max_tokens=request.max_output_tokens,
                    messages=messages,
                    **params,
                )
            except anthropic.AnthropicError as error:
                raise self._translated(error) from error
            return self._read(response)

    def _messages(self, request: GenerationRequest) -> list[dict[str, Any]]:
        messages: list[dict[str, Any]] = []
        for message in request.messages:
            if isinstance(message, AssistantMessage):
                role, content = "assistant", list(self._replayable(message) or _blocks(message))
            elif isinstance(message, ToolResultMessage):
                role = "user"
                content = [
                    {
                        "type": "tool_result",
                        "tool_use_id": message.tool_call_id,
                        "content": message.content,
                        "is_error": message.is_error,
                    }
                ]
            else:
                role, content = "user", [{"type": "text", "text": message.content}]
            # Los resultados de llamadas paralelas tienen que ir juntos en un mismo mensaje.
            if messages and messages[-1]["role"] == role:
                messages[-1]["content"].extend(content)
            else:
                messages.append({"role": role, "content": content})
        return messages

    def _read(self, response: anthropic.types.Message) -> GenerationResult:
        cache_read = response.usage.cache_read_input_tokens or 0
        cache_write = response.usage.cache_creation_input_tokens or 0
        usage = Usage(
            # Anthropic informa los tokens de caché aparte de input_tokens.
            input_tokens=response.usage.input_tokens + cache_read + cache_write,
            output_tokens=response.usage.output_tokens,
            cache_read_tokens=cache_read,
            cache_write_tokens=cache_write,
        )
        reason = response.stop_reason
        if reason == "refusal":
            raise self._refusal(usage)
        if reason not in (
            "end_turn",
            "stop_sequence",
            "tool_use",
            "max_tokens",
            "model_context_window_exceeded",
        ):
            # Incluye schema_enforcement_failed: el contenido se descarta.
            raise self._unexpected(reason, usage)

        return self._result(
            model=response.model,
            text="".join(block.text for block in response.content if block.type == "text"),
            tool_calls=tuple(
                ToolCall(id=block.id, name=block.name, arguments=block.input)
                for block in response.content
                if block.type == "tool_use" and reason == "tool_use"
            ),
            truncated=reason in ("max_tokens", "model_context_window_exceeded"),
            usage=usage,
            state=tuple(
                block.model_dump(mode="json", exclude_unset=True) for block in response.content
            ),
        )

    def _translated(self, error: anthropic.AnthropicError) -> LLMError:
        if isinstance(error, anthropic.APITimeoutError):
            return ProviderTimeoutError("se agotó el tiempo de espera", spec=self.spec)
        if isinstance(error, anthropic.APIStatusError):
            return error_type_for_status(error.status_code)(
                f"respondió HTTP {error.status_code}", spec=self.spec
            )
        return ProviderUnavailableError("no se pudo conectar", spec=self.spec)


def _blocks(message: AssistantMessage) -> list[dict[str, Any]]:
    text = [{"type": "text", "text": message.content}] if message.content else []
    return text + [
        {"type": "tool_use", "id": call.id, "name": call.name, "input": call.arguments}
        for call in message.tool_calls
    ]
