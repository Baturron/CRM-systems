"""Инициализация групп ролей при миграции базы данных."""

from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_migrate
from django.dispatch import receiver


ROLE_PERMISSIONS = {
    "Оператор": {
        "leads": ["add_lead", "view_lead"],
        "advertisements": ["view_campaign_statistics"],
    },
    "Маркетолог": {
        "products": ["add_product", "view_product", "change_product", "delete_product"],
        "advertisements": [
            "add_advertisement",
            "view_advertisement",
            "change_advertisement",
            "delete_advertisement",
            "view_campaign_statistics",
        ],
    },
    "Менеджер": {
        "leads": ["view_lead", "change_lead"],
        "customers": ["add_customer", "view_customer", "change_customer", "delete_customer"],
        "contracts": ["add_contract", "view_contract", "change_contract", "delete_contract"],
        "advertisements": ["view_campaign_statistics"],
    },
}


@receiver(post_migrate, dispatch_uid="accounts.create_default_roles")
def create_default_roles(**kwargs):
    """Создать стандартные роли и назначить разрешения."""
    for role_name, permissions_by_app in ROLE_PERMISSIONS.items():
        group, _ = Group.objects.get_or_create(name=role_name)
        for app_label, codenames in permissions_by_app.items():
            permissions = Permission.objects.filter(
                content_type__app_label=app_label,
                codename__in=codenames,
            )
            group.permissions.add(*permissions)
