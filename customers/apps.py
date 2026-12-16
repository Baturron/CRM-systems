"""Конфигурация приложения активных клиентов."""

from django.apps import AppConfig


class CustomersConfig(AppConfig):
    """Настроить приложение активных клиентов."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "customers"
