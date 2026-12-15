"""Модель рекламной кампании."""

from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse

from products.models import Product


class Advertisement(models.Model):
    """Рекламная кампания и её жизненный цикл."""

    class Status(models.TextChoices):
        """Допустимые статусы рекламной кампании."""

        DRAFT = "draft", "Черновик"
        ACTIVE = "active", "Активна"
        COMPLETED = "completed", "Завершена"

    name = models.CharField("Название рекламной кампании", max_length=150, unique=True)
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="advertisements",
        verbose_name="Услуга",
    )
    channel = models.CharField("Канал продвижения", max_length=100)
    budget = models.DecimalField(
        "Бюджет",
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )
    status = models.CharField(
        "Статус",
        max_length=12,
        choices=Status.choices,
        default=Status.DRAFT,
    )
    started_at = models.DateTimeField("Запущена", null=True, blank=True)
    completed_at = models.DateTimeField("Завершена", null=True, blank=True)

    class Meta:
        """Настройки модели рекламной кампании."""

        ordering = ["name"]
        verbose_name = "рекламная кампания"
        verbose_name_plural = "рекламные кампании"
        permissions = [
            ("view_campaign_statistics", "Может просматривать статистику кампаний")
        ]

    def __str__(self):
        """Вернуть название кампании."""
        return self.name

    def get_absolute_url(self):
        """Вернуть адрес подробной страницы кампании."""
        return reverse("advertisement-detail", args=[self.pk])
