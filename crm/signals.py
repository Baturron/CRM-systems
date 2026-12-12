"""Сигналы для настройки стандартных ролей CRM."""

from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_migrate
from django.dispatch import receiver


ROLE_PERMISSIONS = {
    # Разрешения, автоматически назначаемые пользовательским ролям.
    "Оператор": [
        "add_lead",
        "view_lead",
    ],
    "Маркетолог": [
        "add_product",
        "view_product",
        "change_product",
        "delete_product",
        "add_advertisement",
        "view_advertisement",
        "change_advertisement",
        "delete_advertisement",
    ],
    "Менеджер": [
        "view_lead",
        "change_lead",
        "add_customer",
        "view_customer",
        "change_customer",
        "delete_customer",
        "add_contract",
        "view_contract",
        "change_contract",
        "delete_contract",
    ],
}


@receiver(post_migrate, dispatch_uid="crm.create_default_roles")
def create_default_roles(sender, **kwargs):
    """Создать группы ролей и назначить им разрешения после миграций CRM."""
    if sender.label != "crm":
        return
    for role_name, codenames in ROLE_PERMISSIONS.items():
        group, _ = Group.objects.get_or_create(name=role_name)
        permissions = Permission.objects.filter(
            content_type__app_label="crm",
            codename__in=[*codenames, "view_campaign_statistics"],
        )
        group.permissions.set(permissions)
