"""Конфигурация приложения CRM."""

from django.apps import AppConfig


class CrmConfig(AppConfig):
    """Настройка приложения и регистрация сигналов."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "crm"

    def ready(self):
        """Загрузить обработчики сигналов приложения."""
        from . import signals

        return signals
