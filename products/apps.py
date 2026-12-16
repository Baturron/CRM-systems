"""Конфигурация приложения услуг."""

from django.apps import AppConfig


class ProductsConfig(AppConfig):
    """Настроить приложение услуг."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "products"
