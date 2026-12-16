"""Конфигурация приложения рекламных кампаний."""

from django.apps import AppConfig


class AdvertisementsConfig(AppConfig):
    """Настроить приложение рекламных кампаний."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "advertisements"
