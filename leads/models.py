"""Модель потенциального клиента."""

from django.db import models
from django.urls import reverse

from advertisements.models import Advertisement


class Lead(models.Model):
    """Потенциальный клиент, привлечённый рекламной кампанией."""

    first_name = models.CharField("Имя", max_length=100)
    last_name = models.CharField("Фамилия", max_length=100)
    middle_name = models.CharField("Отчество", max_length=100, blank=True)
    phone = models.CharField("Телефон", max_length=30)
    email = models.EmailField("Email")
    advertisement = models.ForeignKey(
        Advertisement,
        on_delete=models.PROTECT,
        related_name="leads",
        verbose_name="Рекламная кампания",
    )
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    class Meta:
        """Настройки потенциального клиента."""

        ordering = ["last_name", "first_name", "pk"]
        verbose_name = "потенциальный клиент"
        verbose_name_plural = "потенциальные клиенты"

    def __str__(self):
        """Вернуть ФИО потенциального клиента."""
        return f"{self.last_name} {self.first_name}"

    def get_absolute_url(self):
        """Вернуть адрес подробной страницы лида."""
        return reverse("lead-detail", args=[self.pk])
