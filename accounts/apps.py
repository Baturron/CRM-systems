"""Конфигурация ролей и разрешений."""

from django.apps import AppConfig


class AccountsConfig(AppConfig):
    """Настроить приложение учётных записей."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "accounts"

    def ready(self):
        """Загрузить обработчик создания ролей."""
        from . import signals

        return signals
