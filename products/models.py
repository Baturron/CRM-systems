"""Модель предоставляемой компанией услуги."""

from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse


class Product(models.Model):
    """Услуга, предлагаемая компании клиентам."""

    name = models.CharField("Название", max_length=150, unique=True)
    description = models.TextField("Описание")
    cost = models.DecimalField(
        "Стоимость",
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )

    class Meta:
        """Настройки отображения услуги."""

        ordering = ["name"]
        verbose_name = "услуга"
        verbose_name_plural = "услуги"

    def __str__(self):
        """Вернуть название услуги."""
        return self.name

    def get_absolute_url(self):
        """Вернуть адрес подробной страницы услуги."""
        return reverse("product-detail", args=[self.pk])
