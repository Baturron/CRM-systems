"""Модель активного клиента."""

from django.db import models
from django.urls import reverse

from contracts.models import Contract
from leads.models import Lead


class Customer(models.Model):
    """Активный клиент, созданный из потенциального клиента."""

    lead = models.OneToOneField(
        Lead,
        on_delete=models.PROTECT,
        related_name="customer",
        verbose_name="Потенциальный клиент",
    )
    contract = models.ForeignKey(
        Contract,
        on_delete=models.PROTECT,
        related_name="customers",
        verbose_name="Контракт",
    )
    converted_at = models.DateTimeField("Стал активным", auto_now_add=True)

    class Meta:
        """Настройки активного клиента."""

        ordering = ["lead__last_name", "lead__first_name"]
        verbose_name = "активный клиент"
        verbose_name_plural = "активные клиенты"

    def __str__(self):
        """Вернуть ФИО активного клиента."""
        return str(self.lead)

    def get_absolute_url(self):
        """Вернуть адрес подробной страницы активного клиента."""
        return reverse("customer-detail", args=[self.pk])
