import httpx2
from anthropic import AsyncAnthropic
from openai import AsyncOpenAI
from pydantic import SecretStr

from ..config import Settings
from .anthropic_provider import AnthropicProvider
from .errors import ProviderConfigurationError
from .ollama_provider import OllamaProvider
from .openai_provider import OpenAIProvider
from .provider import LLMProvider
from .types import ModelSpec, ProviderName


def create_provider(spec: ModelSpec, settings: Settings) -> LLMProvider:
    """Construye el adaptador de ``spec``. Quien lo crea debe cerrarlo con ``aclose``."""

    def require(value: SecretStr | str | None, variable: str) -> str:
        text = value.get_secret_value() if isinstance(value, SecretStr) else value
        if not text:
            raise ProviderConfigurationError(f"falta configurar {variable}", spec=spec)
        return text

    match spec.provider:
        case ProviderName.OPENAI:
            return OpenAIProvider(
                spec,
                AsyncOpenAI(
                    api_key=require(settings.openai_api_key, "AI_SERVICE_OPENAI_API_KEY"),
                    timeout=settings.llm_timeout_seconds,
                    max_retries=settings.llm_max_retries,
                ),
            )
        case ProviderName.ANTHROPIC:
            return AnthropicProvider(
                spec,
                AsyncAnthropic(
                    api_key=require(settings.anthropic_api_key, "AI_SERVICE_ANTHROPIC_API_KEY"),
                    timeout=settings.llm_timeout_seconds,
                    max_retries=settings.llm_max_retries,
                ),
            )
        case ProviderName.OLLAMA:
            return OllamaProvider(
                spec,
                httpx2.AsyncClient(
                    base_url=require(settings.ollama_base_url, "AI_SERVICE_OLLAMA_BASE_URL"),
                    timeout=settings.llm_timeout_seconds,
                ),
            )
        case _:
            raise ProviderConfigurationError("el proveedor es solo para pruebas", spec=spec)
