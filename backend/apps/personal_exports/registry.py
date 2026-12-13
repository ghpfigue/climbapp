from collections.abc import Callable

from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ImproperlyConfigured


Exporter = Callable[[AbstractUser], object]
_exporters: dict[str, Exporter] = {}


def register_exporter(module: str, exporter: Exporter) -> None:
    """Register in AppConfig.ready(). Return only the supplied owner's data.

    Exporters must filter their queries by that owner and return values supported
    by DjangoJSONEncoder. The module name becomes a key in the JSON document.
    """
    if module in _exporters and _exporters[module] is not exporter:
        raise ImproperlyConfigured(f"An exporter is already registered for {module!r}.")
    _exporters[module] = exporter


def collect_personal_data(owner: AbstractUser) -> dict[str, object]:
    return {module: exporter(owner) for module, exporter in _exporters.items()}
