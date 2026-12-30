import json
import re
from typing import Any

import openai
from openai import AsyncOpenAI
from openai.types.responses import Response
from pydantic import BaseModel

from .errors import (
    LLMError,
    ProviderRateLimitError,
    ProviderRequestError,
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


class OpenAIProvider(LLMProvider):
    """Usa la API Responses sin almacenamiento en OpenAI (``store=False``)."""

    name = ProviderName.OPENAI

    def __init__(self, spec: ModelSpec, client: AsyncOpenAI):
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
            params["instructions"] = request.system
        if request.tools:
            params["tools"] = [
                {
                    "type": "function",
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.input_schema.model_json_schema(),
                    "strict": False,
                }
                for tool in request.tools
            ]
            params["tool_choice"] = "auto" if allow_tools else "none"
        if native_schema:
            params["text"] = {
                "format": {
                    "type": "json_schema",
                    "name": re.sub(r"[^A-Za-z0-9_-]", "_", native_schema.__name__)[:64],
                    "schema": closed_schema(native_schema, _strict_schema, self.spec),
                    "strict": True,
                }
            }

        items = self._input(request)
        with self._reading_response():
            try:
                response = await self._client.responses.create(
                    model=self.spec.model,
                    input=items,
                    max_output_tokens=request.max_output_tokens,
                    store=False,
                    **params,
                )
            except openai.OpenAIError as error:
                raise self._translated(error) from error
            return self._read(response)

    def _input(self, request: GenerationRequest) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        for message in request.messages:
            if isinstance(message, AssistantMessage):
                items.extend(self._replayable(message) or _items(message))
            elif isinstance(message, ToolResultMessage):
                # La API no tiene un indicador de error: se expresa en el contenido.
                output = f"Error: {message.content}" if message.is_error else message.content
                items.append(
                    {
                        "type": "function_call_output",
                        "call_id": message.tool_call_id,
                        "output": output,
                    }
                )
            else:
                items.append({"role": "user", "content": message.content})
        return items

    def _read(self, response: Response) -> GenerationResult:
        usage = None
        if response.usage:
            details = response.usage.input_tokens_details
            usage = Usage(
                input_tokens=response.usage.input_tokens,
                output_tokens=response.usage.output_tokens,
                cache_read_tokens=getattr(details, "cached_tokens", None) or 0,
                cache_write_tokens=getattr(details, "cache_write_tokens", None) or 0,
            )
        if response.status == "failed":
            raise self._failed(response, usage)
        incomplete = response.incomplete_details.reason if response.incomplete_details else None
        if incomplete == "content_filter":
            raise self._refusal(usage)
        truncated = response.status == "incomplete" and incomplete == "max_output_tokens"
        if response.status != "completed" and not truncated:
            raise self._unexpected(incomplete or response.status, usage)

        parts = [
            part for item in response.output if item.type == "message" for part in item.content
        ]
        if any(part.type == "refusal" for part in parts):
            raise self._refusal(usage)
        return self._result(
            model=response.model,
            text="".join(part.text for part in parts if part.type == "output_text"),
            tool_calls=()
            if truncated
            else tuple(
                ToolCall(id=item.call_id, name=item.name, arguments=json.loads(item.arguments))
                for item in response.output
                if item.type == "function_call"
            ),
            truncated=truncated,
            usage=usage,
            state=tuple(
                item.model_dump(mode="json", exclude_unset=True) for item in response.output
            ),
        )

    def _failed(self, response: Response, usage: Usage | None) -> LLMError:
        code = response.error.code if response.error else None
        error_type = {
            "rate_limit_exceeded": ProviderRateLimitError,
            "server_error": ProviderUnavailableError,
        }.get(code, ProviderRequestError)
        return error_type(f"la generación falló ({code})", spec=self.spec, usage=usage)

    def _translated(self, error: openai.OpenAIError) -> LLMError:
        if isinstance(error, openai.APITimeoutError):
            return ProviderTimeoutError("se agotó el tiempo de espera", spec=self.spec)
        if isinstance(error, openai.APIStatusError):
            return error_type_for_status(error.status_code)(
                f"respondió HTTP {error.status_code}", spec=self.spec
            )
        return ProviderUnavailableError("no se pudo conectar", spec=self.spec)


def _strict_schema(schema: type[BaseModel]) -> dict[str, Any]:
    return openai.pydantic_function_tool(schema)["function"]["parameters"]


def _items(message: AssistantMessage) -> list[dict[str, Any]]:
    text = [{"role": "assistant", "content": message.content}] if message.content else []
    return text + [
        {
            "type": "function_call",
            "call_id": call.id,
            "name": call.name,
            "arguments": json.dumps(call.arguments, ensure_ascii=False),
        }
        for call in message.tool_calls
    ]
