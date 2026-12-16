"""Модель контракта."""

from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse

from products.models import Product


class Contract(models.Model):
    """Контракт на предоставление услуги."""

    name = models.CharField("Название", max_length=150, unique=True)
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="contracts",
        verbose_name="Услуга",
    )
    document = models.FileField("Документ", upload_to="contracts/")
    start_date = models.DateField("Дата заключения")
    end_date = models.DateField("Действует до")
    cost = models.DecimalField(
        "Сумма",
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )

    class Meta:
        """Настройки модели контракта."""

        ordering = ["-start_date", "name"]
        verbose_name = "контракт"
        verbose_name_plural = "контракты"

    def __str__(self):
        """Вернуть название контракта."""
        return self.name

    def get_absolute_url(self):
        """Вернуть адрес подробной страницы контракта."""
        return reverse("contract-detail", args=[self.pk])
