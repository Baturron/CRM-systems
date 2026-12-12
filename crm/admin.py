"""Настройка административных списков CRM."""

from django.contrib import admin

from .models import Advertisement, Contract, Customer, Lead, Product


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Управление услугами в административной панели."""

    list_display = ("name", "cost")
    search_fields = ("name",)


@admin.register(Advertisement)
class AdvertisementAdmin(admin.ModelAdmin):
    """Управление рекламными кампаниями в административной панели."""

    list_display = ("name", "product", "channel", "budget", "status")
    list_filter = ("channel", "status")
    search_fields = ("name",)


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    """Управление потенциальными клиентами в административной панели."""

    list_display = ("last_name", "first_name", "phone", "email", "advertisement")
    list_filter = ("advertisement",)
    search_fields = ("first_name", "last_name", "email", "phone")


@admin.register(Contract)
class ContractAdmin(admin.ModelAdmin):
    """Управление контрактами в административной панели."""

    list_display = ("name", "product", "start_date", "end_date", "cost")
    search_fields = ("name",)


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    """Управление активными клиентами в административной панели."""

    list_display = ("lead", "contract", "converted_at")
    search_fields = ("lead__first_name", "lead__last_name")
