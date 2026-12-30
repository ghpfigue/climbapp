"""Comportamiento común de la abstracción, con el proveedor fake."""

import pytest
from pydantic import BaseModel, Field

from app.llm import (
    AssistantMessage,
    FinishReason,
    GenerationRequest,
    InvalidOutputError,
    OutputTruncatedError,
    ProviderTimeoutError,
    StructuredOutput,
    ToolCall,
    ToolDefinition,
    ToolResultMessage,
    UnsupportedCapabilityError,
    Usage,
    UserMessage,
)
from app.llm.fake import FAKE_CAPABILITIES, FakeProvider, FakeReply

pytestmark = pytest.mark.anyio


class Session(BaseModel):
    focus: str
    minutes: int = Field(ge=10, le=240)


REQUEST = GenerationRequest(messages=(UserMessage(content="Armá una sesión"),))
VALID = '{"focus": "fuerza", "minutes": 60}'
TOOL = ToolDefinition(name="crear_sesion", description="Crea una sesión", input_schema=Session)


def capabilities(**changes):
    return FAKE_CAPABILITIES.model_copy(update=changes)


async def test_structured_output_is_validated():
    provider = FakeProvider([VALID])

    result = await provider.generate_structured(REQUEST, Session)

    assert result.output == Session(focus="fuerza", minutes=60)
    assert result.generation.usage == Usage(input_tokens=10, output_tokens=5)
    assert provider.requests == [REQUEST]


@pytest.mark.parametrize(
    ("text", "issue"),
    [
        ('{"focus": "dato-privado", "minutes": 999}', ("minutes", "less_than_equal")),
        ('{"focus": "dato-privado"}', ("minutes", "missing")),
        ("dato-privado", ("", "json_invalid")),
        ("", ("", "json_invalid")),
    ],
)
async def test_invalid_structured_output_is_a_typed_error_without_content(text, issue):
    with pytest.raises(InvalidOutputError) as caught:
        await FakeProvider([text]).generate_structured(REQUEST, Session)

    assert caught.value.issues == (issue,)
    assert caught.value.usage == Usage(input_tokens=10, output_tokens=5)
    assert "dato-privado" not in str(caught.value) + repr(caught.value.issues)


async def test_truncated_structured_output_is_rejected_even_if_it_parses():
    provider = FakeProvider([FakeReply(text=VALID, truncated=True)])

    with pytest.raises(OutputTruncatedError):
        await provider.generate_structured(REQUEST, Session)


@pytest.mark.parametrize("text", [VALID, f"Acá va:\n```json\n{VALID}\n```\nSuerte."])
async def test_prompt_fallback_sends_schema_and_validates(text):
    provider = FakeProvider(
        [text], capabilities=capabilities(structured_output=StructuredOutput.PROMPT)
    )
    request = REQUEST.model_copy(update={"system": "Sos coach."})

    result = await provider.generate_structured(request, Session)

    assert result.output.minutes == 60
    system = provider.requests[0].system
    assert system.startswith("Sos coach.\n\n")
    assert '"minutes"' in system


async def test_prompt_fallback_keeps_code_fences_inside_json_values():
    provider = FakeProvider(
        ['{"focus": "```\\nx```", "minutes": 60}'],
        capabilities=capabilities(structured_output=StructuredOutput.PROMPT),
    )

    result = await provider.generate_structured(REQUEST, Session)

    assert result.output.focus == "```\nx```"


async def test_missing_capabilities_are_reported_without_calling_the_provider():
    provider = FakeProvider(
        [VALID],
        capabilities=capabilities(
            structured_output=StructuredOutput.UNSUPPORTED, tool_calling=False
        ),
    )

    with pytest.raises(UnsupportedCapabilityError):
        await provider.generate_structured(REQUEST, Session)
    with pytest.raises(UnsupportedCapabilityError):
        await provider.generate(REQUEST.model_copy(update={"tools": (TOOL,)}))
    assert provider.requests == []


async def test_tool_turn_can_be_continued():
    call = ToolCall(id="1", name=TOOL.name, arguments={"focus": "fuerza", "minutes": 60})
    provider = FakeProvider([FakeReply(tool_calls=(call,)), "Listo"])
    request = REQUEST.model_copy(update={"tools": (TOOL,)})

    first = await provider.generate(request)
    assert first.finish_reason is FinishReason.TOOL_CALLS
    assert first.message == AssistantMessage(tool_calls=(call,))

    answer = ToolResultMessage(tool_call_id="1", tool_name=TOOL.name, content="ok")
    history = (*request.messages, first.message, answer)
    second = await provider.generate(request.model_copy(update={"messages": history}))
    assert second.finish_reason is FinishReason.STOP
    assert second.message.content == "Listo"


async def test_truncated_tool_calls_are_discarded():
    call = ToolCall(id="1", name=TOOL.name, arguments={})
    provider = FakeProvider([FakeReply(tool_calls=(call,), truncated=True)])

    result = await provider.generate(REQUEST.model_copy(update={"tools": (TOOL,)}))

    assert result.finish_reason is FinishReason.LENGTH
    assert result.message.tool_calls == ()


async def test_output_limit_is_capped_by_the_model():
    provider = FakeProvider(["a"], capabilities=capabilities(max_output_tokens=100))

    await provider.generate(REQUEST)

    assert provider.requests[0].max_output_tokens == 100


async def test_scripted_errors_are_raised():
    provider = FakeProvider([ProviderTimeoutError])

    with pytest.raises(ProviderTimeoutError) as caught:
        await provider.generate(REQUEST)
    assert caught.value.retryable
