"""Административная настройка рекламных кампаний."""

from django.contrib import admin

from .models import Advertisement


@admin.register(Advertisement)
class AdvertisementAdmin(admin.ModelAdmin):
    """Настроить список рекламных кампаний."""

    list_display = ("name", "product", "channel", "budget", "status")
    list_filter = ("channel", "status")
    search_fields = ("name",)
