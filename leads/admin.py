"""Административная настройка потенциальных клиентов."""

from django.contrib import admin

from .models import Lead


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    """Настроить список потенциальных клиентов."""

    list_display = ("last_name", "first_name", "phone", "email", "advertisement")
    list_filter = ("advertisement",)
    search_fields = ("first_name", "last_name", "email", "phone")
