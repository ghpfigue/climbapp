from django.apps import AppConfig


class IdentityConfig(AppConfig):
    name = "apps.identity"

    def ready(self) -> None:
        from apps.personal_exports.registry import register_exporter

        from .exports import export_account

        register_exporter(self.label, export_account)
