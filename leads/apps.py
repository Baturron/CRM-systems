"""Конфигурация приложения потенциальных клиентов."""

from django.apps import AppConfig


class LeadsConfig(AppConfig):
    """Настроить приложение потенциальных клиентов."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "leads"
