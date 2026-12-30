from typing import Any
from uuid import uuid4

import httpx2
from pydantic import BaseModel

from .errors import ProviderTimeoutError, ProviderUnavailableError, error_type_for_status
from .provider import LLMProvider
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


class OllamaProvider(LLMProvider):
    """Habla directo con ``/api/chat``.

    El cliente oficial de Python descarta ``$ref`` y ``anyOf`` en los parámetros de las
    herramientas, así que el modelo recibiría campos anidados y opcionales sin tipo.
    """

    name = ProviderName.OLLAMA

    def __init__(self, spec: ModelSpec, client: httpx2.AsyncClient):
        super().__init__(spec)
        self._client = client

    async def aclose(self) -> None:
        await self._client.aclose()

    async def _complete(
        self,
        request: GenerationRequest,
        *,
        native_schema: type[BaseModel] | None,
        allow_tools: bool,
    ) -> GenerationResult:
        body: dict[str, Any] = {
            "model": self.spec.model,
            "messages": self._messages(request),
            "stream": False,
            "options": {
                # Sin num_ctx, Ollama usa una ventana chica y recorta el historial sin avisar.
                "num_ctx": self.capabilities.context_window,
                "num_predict": request.max_output_tokens,
            },
        }
        if native_schema:
            body["format"] = native_schema.model_json_schema()
        # Ollama no tiene tool_choice: para impedir llamadas se omiten las herramientas.
        if request.tools and allow_tools:
            body["tools"] = [
                {
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description,
                        "parameters": tool.input_schema.model_json_schema(),
                    },
                }
                for tool in request.tools
            ]

        try:
            response = await self._client.post("/api/chat", json=body)
        except httpx2.TimeoutException as error:
            raise ProviderTimeoutError("se agotó el tiempo de espera", spec=self.spec) from error
        except httpx2.RequestError as error:
            raise ProviderUnavailableError("no se pudo conectar", spec=self.spec) from error
        if not response.is_success:
            raise error_type_for_status(response.status_code)(
                f"respondió HTTP {response.status_code}", spec=self.spec
            )
        with self._reading_response():
            return self._read(response.json())

    def _messages(self, request: GenerationRequest) -> list[dict[str, Any]]:
        messages: list[dict[str, Any]] = []
        if request.system:
            messages.append({"role": "system", "content": request.system})
        for message in request.messages:
            if isinstance(message, AssistantMessage):
                messages.extend(self._replayable(message) or [_assistant(message)])
            elif isinstance(message, ToolResultMessage):
                # Ollama no tiene un indicador de error: se expresa en el contenido.
                content = f"Error: {message.content}" if message.is_error else message.content
                messages.append(
                    {"role": "tool", "tool_name": message.tool_name, "content": content}
                )
            else:
                messages.append({"role": "user", "content": message.content})
        return messages

    def _read(self, body: dict[str, Any]) -> GenerationResult:
        usage = None
        if "prompt_eval_count" in body and "eval_count" in body:
            usage = Usage(
                input_tokens=body["prompt_eval_count"], output_tokens=body["eval_count"]
            )
        reason = body["done_reason"]
        if reason not in ("stop", "length"):
            raise self._unexpected(reason, usage)
        message = body["message"]
        return self._result(
            model=body["model"],
            text=message.get("content") or "",
            tool_calls=tuple(
                ToolCall(
                    # Las versiones que no asignan identificador vinculan el resultado por nombre.
                    id=call.get("id") or f"call_{uuid4().hex}",
                    name=call["function"]["name"],
                    arguments=call["function"]["arguments"],
                )
                for call in message.get("tool_calls") or ()
            ),
            truncated=reason == "length",
            usage=usage,
            state=(message,),
        )


def _assistant(message: AssistantMessage) -> dict[str, Any]:
    native: dict[str, Any] = {"role": "assistant", "content": message.content}
    if message.tool_calls:
        native["tool_calls"] = [
            {"function": {"name": call.name, "arguments": call.arguments}}
            for call in message.tool_calls
        ]
    return native
