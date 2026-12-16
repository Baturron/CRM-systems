"""Административная настройка активных клиентов."""

from django.contrib import admin

from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    """Настроить список активных клиентов."""

    list_display = ("lead", "contract", "converted_at")
    search_fields = ("lead__first_name", "lead__last_name")
