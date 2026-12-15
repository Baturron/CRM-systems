"""Конфигурация приложения CRM."""

from django.apps import AppConfig


class CrmConfig(AppConfig):
    """Совместимость прежнего маршрута CRM."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "crm"
