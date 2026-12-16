"""Конфигурация приложения контрактов."""

from django.apps import AppConfig


class ContractsConfig(AppConfig):
    """Настроить приложение контрактов."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "contracts"
