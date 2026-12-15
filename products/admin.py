"""Административная настройка услуг."""

from django.contrib import admin

from .models import Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Настроить список услуг в Django Admin."""

    list_display = ("name", "cost")
    search_fields = ("name",)
