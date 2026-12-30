from pydantic import NonNegativeInt, PositiveFloat, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="AI_SERVICE_")

    name: str = "ClimbApp AI Service"

    # Un proveedor queda habilitado solo si tiene su credencial o dirección.
    openai_api_key: SecretStr | None = None
    anthropic_api_key: SecretStr | None = None
    ollama_base_url: str | None = None
    # Por intento: los SDK de OpenAI y Anthropic reintentan hasta llm_max_retries veces.
    llm_timeout_seconds: PositiveFloat = 300
    llm_max_retries: NonNegativeInt = 2
