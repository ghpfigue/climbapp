from dataclasses import dataclass

from .models import ConsentType


@dataclass(frozen=True)
class ConsentNotice:
    version: int
    text: str


# Increase the version for this type whenever its text changes.
CURRENT_NOTICES: dict[str, ConsentNotice] = {
    ConsentType.HEALTH_DATA: ConsentNotice(
        1,
        "Autorizo a ClimbApp a procesar los datos de salud que aporte, como lesiones y "
        "mediciones corporales, para personalizar mi planificación y seguimiento deportivo. "
        "Puedo retirar este consentimiento desde los ajustes de privacidad.",
    ),
    ConsentType.EXTERNAL_AI: ConsentNotice(
        1,
        "Autorizo a ClimbApp a enviar la información deportiva necesaria, excluidos los datos "
        "sensibles, a proveedores externos de IA para generar propuestas y respuestas personalizadas. "
        "Puedo retirar este consentimiento desde los ajustes de privacidad.",
    ),
    ConsentType.EXTERNAL_AI_SENSITIVE_DATA: ConsentNotice(
        1,
        "Autorizo a ClimbApp a enviar a proveedores externos de IA los datos sensibles que aporte, "
        "como lesiones y mediciones corporales, cuando sean necesarios para personalizar propuestas "
        "y respuestas. Puedo retirar este consentimiento desde los ajustes de privacidad.",
    ),
}
