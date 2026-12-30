"""Pruebas de contrato de los adaptadores contra respuestas HTTP simuladas."""

import json

import anthropic
import httpx
import httpx2
import openai
import pytest
from pydantic import BaseModel, Field

from app.config import Settings
from app.llm import (
    AssistantMessage,
    Capabilities,
    FinishReason,
    GenerationRequest,
    InvalidOutputError,
    ModelRefusalError,
    ModelSpec,
    OutputTruncatedError,
    ProviderAuthenticationError,
    ProviderConfigurationError,
    ProviderName,
    ProviderRateLimitError,
    ProviderRequestError,
    ProviderTimeoutError,
    ProviderUnavailableError,
    StructuredOutput,
    ToolCall,
    ToolDefinition,
    ToolResultMessage,
    UnsupportedCapabilityError,
    Usage,
    UserMessage,
    create_provider,
)
from app.llm.anthropic_provider import AnthropicProvider
from app.llm.ollama_provider import OllamaProvider
from app.llm.openai_provider import OpenAIProvider

pytestmark = pytest.mark.anyio

NAMES = ["openai", "anthropic", "ollama"]


class Block(BaseModel):
    name: str
    minutes: int = Field(ge=1)


class Plan(BaseModel):
    title: str
    blocks: list[Block]
    warmup: Block | None


class OpenPlan(BaseModel):
    load_by_day: dict[str, int]


PLAN = {"title": "Base", "blocks": [{"name": "Campus", "minutes": 20}], "warmup": None}
REQUEST = GenerationRequest(system="Sos coach.", messages=(UserMessage(content="Hola"),))
TOOL = ToolDefinition(name="crear_plan", description="Crea un plan", input_schema=Plan)
TOOL_REQUEST = REQUEST.model_copy(update={"tools": (TOOL,)})


def spec_for(name, **changes):
    values = {
        "tool_calling": True,
        "structured_output": StructuredOutput.NATIVE,
        "context_window": 32_000,
        "max_output_tokens": 4_000,
    }
    return ModelSpec(
        provider=name, model="modelo-x", capabilities=Capabilities(**(values | changes))
    )


class Harness:
    """Adaptador real sobre un transporte en memoria que graba los cuerpos enviados."""

    def __init__(self, name, *replies, **capabilities):
        self.sent = []
        self._replies = iter(replies)
        spec = spec_for(name, **capabilities)
        if name == "openai":
            http = httpx.AsyncClient(transport=httpx.MockTransport(self._handler(httpx)))
            client = openai.AsyncOpenAI(api_key="k", max_retries=0, http_client=http)
            self.provider = OpenAIProvider(spec, client)
        elif name == "anthropic":
            http = httpx2.AsyncClient(transport=httpx2.MockTransport(self._handler(httpx2)))
            client = anthropic.AsyncAnthropic(api_key="k", max_retries=0, http_client=http)
            self.provider = AnthropicProvider(spec, client)
        else:
            transport = httpx2.MockTransport(self._handler(httpx2))
            client = httpx2.AsyncClient(base_url="http://ollama.test", transport=transport)
            self.provider = OllamaProvider(spec, client)

    def _handler(self, library):
        def handle(request):
            self.sent.append(json.loads(request.content))
            reply = next(self._replies)
            if reply == "timeout":
                raise library.ReadTimeout("tarde", request=request)
            if reply == "disconnected":
                raise library.ConnectError("sin conexión", request=request)
            if isinstance(reply, int):
                return library.Response(reply, json={"error": {"message": "x", "type": "x"}})
            if isinstance(reply, str):
                headers = {"content-type": "application/json"}
                return library.Response(200, content=reply, headers=headers)
            return library.Response(200, json=reply)

        return handle


def reply(name, text="", *, calls=(), stop=None):
    """Respuesta exitosa del proveedor. ``stop`` es la causa de corte nativa."""
    if name == "openai":
        output = [{"type": "reasoning", "id": "rs_1", "summary": [], "encrypted_content": "zzz"}]
        if text:
            content = [{"type": "output_text", "text": text, "annotations": []}]
            output.append(
                {
                    "type": "message",
                    "id": "msg_1",
                    "role": "assistant",
                    "status": "completed",
                    "content": content,
                }
            )
        output += [
            {
                "type": "function_call",
                "id": f"fc_{id}",
                "call_id": id,
                "name": "crear_plan",
                "arguments": json.dumps(PLAN),
            }
            for id in calls
        ]
        return {
            "id": "resp_1",
            "object": "response",
            "model": "modelo-x-1",
            "status": "incomplete" if stop else "completed",
            "incomplete_details": {"reason": stop} if stop else None,
            "output": output,
            "usage": {
                "input_tokens": 12,
                "input_tokens_details": {"cached_tokens": 4, "cache_write_tokens": 2},
                "output_tokens": 7,
                "output_tokens_details": {"reasoning_tokens": 1},
                "total_tokens": 19,
            },
        }
    if name == "anthropic":
        content = [{"type": "thinking", "thinking": "", "signature": "zzz"}]
        if text:
            content.append({"type": "text", "text": text})
        content += [
            {"type": "tool_use", "id": id, "name": "crear_plan", "input": PLAN} for id in calls
        ]
        return {
            "id": "msg_1",
            "type": "message",
            "role": "assistant",
            "model": "modelo-x-1",
            "content": content,
            "stop_reason": stop or ("tool_use" if calls else "end_turn"),
            "stop_sequence": None,
            "usage": {
                "input_tokens": 6,
                "cache_read_input_tokens": 4,
                "cache_creation_input_tokens": 2,
                "output_tokens": 7,
            },
        }
    message = {"role": "assistant", "content": text, "thinking": "zzz"}
    if calls:
        message["tool_calls"] = [
            {"id": id, "function": {"name": "crear_plan", "arguments": PLAN}} for id in calls
        ]
    return {
        "model": "modelo-x-1",
        "message": message,
        "done": True,
        "done_reason": stop or "stop",
        "prompt_eval_count": 12,
        "eval_count": 7,
    }


TRUNCATED = {"openai": "max_output_tokens", "anthropic": "max_tokens", "ollama": "length"}


def native_schema(name, body):
    if name == "openai":
        assert body["text"]["format"]["strict"] is True
        return body["text"]["format"]["schema"]
    if name == "anthropic":
        return body["output_config"]["format"]["schema"]
    return body["format"]


@pytest.mark.parametrize("name", NAMES)
async def test_native_structured_output(name):
    harness = Harness(name, reply(name, json.dumps(PLAN)))

    result = await harness.provider.generate_structured(REQUEST, Plan)

    assert result.output == Plan(**PLAN)
    assert set(native_schema(name, harness.sent[0])["properties"]) == set(PLAN)
    assert result.generation.model == "modelo-x-1"
    cache = {} if name == "ollama" else {"cache_read_tokens": 4, "cache_write_tokens": 2}
    assert result.generation.usage == Usage(input_tokens=12, output_tokens=7, **cache)


@pytest.mark.parametrize("name", NAMES)
async def test_prompt_fallback_does_not_use_native_format(name):
    harness = Harness(
        name, reply(name, json.dumps(PLAN)), structured_output=StructuredOutput.PROMPT
    )

    result = await harness.provider.generate_structured(REQUEST, Plan)

    assert result.output == Plan(**PLAN)
    body = harness.sent[0]
    assert not {"text", "output_config", "format"} & body.keys()
    assert "JSON Schema" in json.dumps(body)


@pytest.mark.parametrize("name", NAMES)
async def test_constraints_lost_in_the_native_schema_are_still_validated(name):
    invalid = PLAN | {"blocks": [{"name": "Campus", "minutes": 0}]}

    with pytest.raises(InvalidOutputError) as caught:
        await Harness(name, reply(name, json.dumps(invalid))).provider.generate_structured(
            REQUEST, Plan
        )
    assert caught.value.issues == (("blocks.0.minutes", "greater_than_equal"),)


@pytest.mark.parametrize("name", ["openai", "anthropic"])
async def test_open_objects_are_reported_before_calling(name):
    harness = Harness(name)

    with pytest.raises(UnsupportedCapabilityError):
        await harness.provider.generate_structured(REQUEST, OpenPlan)
    assert harness.sent == []


@pytest.mark.parametrize("name", NAMES)
async def test_truncation(name):
    cut = reply(name, '{"title"', stop=TRUNCATED[name])
    harness = Harness(name, cut, cut)

    result = await harness.provider.generate(REQUEST)
    assert result.finish_reason is FinishReason.LENGTH
    assert result.message.provider_state is None
    with pytest.raises(OutputTruncatedError):
        await harness.provider.generate_structured(REQUEST, Plan)


@pytest.mark.parametrize("name", NAMES)
async def test_tool_round_trip_replays_the_native_turn(name):
    harness = Harness(name, reply(name, "Voy", calls=("a", "b")), reply(name, "Listo"))

    first = await harness.provider.generate(TOOL_REQUEST)

    assert first.finish_reason is FinishReason.TOOL_CALLS
    assert first.message.tool_calls == tuple(
        ToolCall(id=id, name="crear_plan", arguments=PLAN) for id in ("a", "b")
    )
    # El historial tiene que sobrevivir a la serialización.
    message = AssistantMessage.model_validate_json(first.message.model_dump_json())
    results = (
        ToolResultMessage(tool_call_id="a", tool_name="crear_plan", content="ok"),
        ToolResultMessage(tool_call_id="b", tool_name="crear_plan", content="mal", is_error=True),
    )
    second = await harness.provider.generate(
        TOOL_REQUEST.model_copy(update={"messages": (*REQUEST.messages, message, *results)})
    )

    assert second.message.content == "Listo"
    first_body, body = harness.sent
    # Los campos anidados y opcionales de la herramienta llegan completos.
    assert '"$ref": "#/$defs/Block"' in json.dumps(first_body["tools"])
    if name == "openai":
        assert body["store"] is False
        assert [item.get("type") for item in body["input"]] == [
            None,
            "reasoning",
            "message",
            "function_call",
            "function_call",
            "function_call_output",
            "function_call_output",
        ]
        assert body["input"][1]["encrypted_content"] == "zzz"
        assert body["input"][-1]["output"] == "Error: mal"
    elif name == "anthropic":
        assert [m["role"] for m in body["messages"]] == ["user", "assistant", "user"]
        assert body["messages"][1]["content"][0]["signature"] == "zzz"
        assert [r["is_error"] for r in body["messages"][2]["content"]] == [False, True]
    else:
        assert body["options"] == {"num_ctx": 32_000, "num_predict": 4_000}
        assert [m["role"] for m in body["messages"]] == [
            "system",
            "user",
            "assistant",
            "tool",
            "tool",
        ]
        assert body["messages"][2]["thinking"] == "zzz"
        assert body["messages"][-1]["content"] == "Error: mal"


@pytest.mark.parametrize("name", NAMES)
async def test_history_from_another_provider_is_rebuilt(name):
    source = "ollama" if name != "ollama" else "openai"
    foreign = await Harness(source, reply(source, "Voy", calls=("a",))).provider.generate(
        TOOL_REQUEST
    )
    harness = Harness(name, reply(name, "Listo"))
    result = ToolResultMessage(tool_call_id="a", tool_name="crear_plan", content="ok")

    await harness.provider.generate(
        TOOL_REQUEST.model_copy(
            update={"messages": (*REQUEST.messages, foreign.message, result)}
        )
    )

    sent = json.dumps(harness.sent[0])
    assert "zzz" not in sent
    assert "Voy" in sent and "Campus" in sent


@pytest.mark.parametrize("name", NAMES)
async def test_structured_output_prevents_tool_calls(name):
    harness = Harness(name, reply(name, json.dumps(PLAN)))

    await harness.provider.generate_structured(TOOL_REQUEST, Plan)

    body = harness.sent[0]
    if name == "ollama":
        assert "tools" not in body
    else:
        assert body["tools"]
        assert body["tool_choice"] == ("none" if name == "openai" else {"type": "none"})


@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize(
    ("failure", "error", "retryable"),
    [
        ("timeout", ProviderTimeoutError, True),
        ("disconnected", ProviderUnavailableError, True),
        (429, ProviderRateLimitError, True),
        (503, ProviderUnavailableError, True),
        (401, ProviderAuthenticationError, False),
        (400, ProviderRequestError, False),
        ("{no es json", InvalidOutputError, True),
        ("{}", InvalidOutputError, True),
        ("[]", InvalidOutputError, True),
    ],
)
async def test_provider_failures_are_typed(name, failure, error, retryable):
    with pytest.raises(error) as caught:
        await Harness(name, failure).provider.generate(REQUEST)
    assert type(caught.value) is error
    assert caught.value.retryable is retryable


@pytest.mark.parametrize(
    ("name", "stop", "error"),
    [
        ("anthropic", "refusal", ModelRefusalError),
        ("anthropic", "schema_enforcement_failed", InvalidOutputError),
        ("openai", "content_filter", ModelRefusalError),
        ("ollama", "load", InvalidOutputError),
    ],
)
async def test_unusable_stop_reasons_keep_usage(name, stop, error):
    with pytest.raises(error) as caught:
        await Harness(name, reply(name, json.dumps(PLAN), stop=stop)).provider.generate_structured(
            REQUEST, Plan
        )
    assert caught.value.usage.output_tokens == 7


async def test_openai_refusal_and_failed_generation():
    refused = reply("openai", "x")
    refused["output"][1]["content"] = [{"type": "refusal", "refusal": "No"}]
    failed = reply("openai") | {
        "status": "failed",
        "error": {"code": "rate_limit_exceeded", "message": "x"},
    }
    harness = Harness("openai", refused, failed)

    with pytest.raises(ModelRefusalError):
        await harness.provider.generate(REQUEST)
    with pytest.raises(ProviderRateLimitError):
        await harness.provider.generate(REQUEST)


@pytest.mark.parametrize(
    ("name", "variable", "value", "provider_type"),
    [
        ("openai", "AI_SERVICE_OPENAI_API_KEY", "clave-secreta", OpenAIProvider),
        ("anthropic", "AI_SERVICE_ANTHROPIC_API_KEY", "clave-secreta", AnthropicProvider),
        ("ollama", "AI_SERVICE_OLLAMA_BASE_URL", "http://ollama.test", OllamaProvider),
    ],
)
async def test_factory_requires_configuration(monkeypatch, name, variable, value, provider_type):
    # Compose pasa las variables sin definir como texto vacío.
    monkeypatch.setenv(variable, "")
    with pytest.raises(ProviderConfigurationError, match=variable):
        create_provider(spec_for(name), Settings())

    monkeypatch.setenv(variable, value)
    settings = Settings()
    provider = create_provider(spec_for(name), settings)
    assert type(provider) is provider_type
    assert provider.capabilities.context_window == 32_000
    assert "clave-secreta" not in repr(settings)
    await provider.aclose()


def test_factory_rejects_the_fake_provider():
    with pytest.raises(ProviderConfigurationError):
        create_provider(spec_for(ProviderName.FAKE), Settings())
