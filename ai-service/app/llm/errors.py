"""Errores tipados de la capa LLM.

Quien llama decide según la clase y ``retryable``, sin conocer las excepciones de cada SDK. Los
mensajes nunca incluyen contenido generado ni enviado: pueden terminar en logs y trazas.
"""

from pydantic import ValidationError

from .types import ModelSpec, Usage


class LLMError(Exception):
    retryable = False

    def __init__(self, message: str, *, spec: ModelSpec, usage: Usage | None = None):
        super().__init__(f"{spec.provider}/{spec.model}: {message}")
        self.spec = spec
        # Consumo de la llamada fallida, si el proveedor lo informó: los tokens se cobran igual.
        self.usage = usage


class ProviderConfigurationError(LLMError):
    """Falta configuración para usar el proveedor."""


class UnsupportedCapabilityError(LLMError):
    """El modelo no puede cumplir lo pedido. Se detecta antes de llamar al proveedor."""


class ProviderAuthenticationError(LLMError):
    """El proveedor rechazó las credenciales o los permisos."""


class ProviderRequestError(LLMError):
    """El proveedor rechazó la solicitud; repetirla sin cambios no sirve."""


class ProviderRateLimitError(LLMError):
    retryable = True


class ProviderTimeoutError(LLMError):
    retryable = True


class ProviderUnavailableError(LLMError):
    """No hubo conexión o el proveedor falló."""

    retryable = True


class ModelRefusalError(LLMError):
    """El modelo o los filtros del proveedor se negaron a responder."""


class OutputTruncatedError(LLMError):
    """La salida estructurada se cortó por el límite de tokens."""


class InvalidOutputError(LLMError):
    """La respuesta está mal formada o no cumple el esquema.

    ``issues`` describe qué falló como pares ``(ubicación, tipo de error)``, sin los valores.
    """

    retryable = True

    def __init__(
        self,
        message: str,
        *,
        spec: ModelSpec,
        usage: Usage | None = None,
        issues: tuple[tuple[str, str], ...] = (),
    ):
        super().__init__(message, spec=spec, usage=usage)
        self.issues = issues

    @staticmethod
    def issues_from(error: ValidationError) -> tuple[tuple[str, str], ...]:
        details = error.errors(include_url=False, include_context=False, include_input=False)
        return tuple((".".join(map(str, item["loc"])), item["type"]) for item in details)


def error_type_for_status(status_code: int) -> type[LLMError]:
    if status_code in (401, 403):
        return ProviderAuthenticationError
    if status_code == 408:
        return ProviderTimeoutError
    if status_code == 429:
        return ProviderRateLimitError
    if status_code >= 500:
        return ProviderUnavailableError
    return ProviderRequestError
