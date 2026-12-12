"""Модели услуг, маркетинговых кампаний и отношений с клиентами."""

from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse


class Product(models.Model):
    """Услуга, предлагаемая компанией клиентам."""

    name = models.CharField("Название", max_length=150, unique=True)
    description = models.TextField("Описание")
    cost = models.DecimalField("Стоимость", max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])

    class Meta:
        """Настройки отображения модели услуги."""

        ordering = ["name"]
        verbose_name = "услуга"
        verbose_name_plural = "услуги"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        """Вернуть адрес подробной страницы услуги."""
        return reverse("product-detail", args=[self.pk])


class Advertisement(models.Model):
    """Рекламная кампания и её бюджет."""

    class Status(models.TextChoices):
        """Допустимые этапы жизненного цикла рекламной кампании."""

        DRAFT = "draft", "Черновик"
        ACTIVE = "active", "Активна"
        COMPLETED = "completed", "Завершена"

    name = models.CharField("Название рекламной кампании", max_length=150, unique=True)
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="advertisements", verbose_name="Услуга")
    channel = models.CharField("Канал продвижения", max_length=100)
    budget = models.DecimalField(
        "Бюджет", max_digits=12, decimal_places=2, validators=[MinValueValidator(0.01)]
    )
    status = models.CharField("Статус", max_length=12, choices=Status.choices, default=Status.DRAFT)
    started_at = models.DateTimeField("Запущена", null=True, blank=True)
    completed_at = models.DateTimeField("Завершена", null=True, blank=True)

    class Meta:
        """Настройки модели кампании и разрешение для просмотра статистики."""

        ordering = ["name"]
        verbose_name = "рекламная кампания"
        verbose_name_plural = "рекламные кампании"
        permissions = [("view_campaign_statistics", "Может просматривать статистику кампаний")]

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        """Вернуть адрес подробной страницы кампании."""
        return reverse("advertisement-detail", args=[self.pk])


class Lead(models.Model):
    """Потенциальный клиент и источник его привлечения."""

    first_name = models.CharField("Имя", max_length=100)
    last_name = models.CharField("Фамилия", max_length=100)
    middle_name = models.CharField("Отчество", max_length=100, blank=True)
    phone = models.CharField("Телефон", max_length=30)
    email = models.EmailField("Email")
    advertisement = models.ForeignKey(
        Advertisement, on_delete=models.PROTECT, related_name="leads", verbose_name="Рекламная кампания"
    )
    created_at = models.DateTimeField("Создан", auto_now_add=True)

    class Meta:
        """Настройки сортировки и названий модели потенциального клиента."""

        ordering = ["last_name", "first_name", "pk"]
        verbose_name = "потенциальный клиент"
        verbose_name_plural = "потенциальные клиенты"

    def __str__(self):
        return f"{self.last_name} {self.first_name}"

    def get_absolute_url(self):
        """Вернуть адрес подробной страницы потенциального клиента."""
        return reverse("lead-detail", args=[self.pk])


class Contract(models.Model):
    """Контракт на предоставление услуги и его документ."""

    name = models.CharField("Название", max_length=150, unique=True)
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="contracts", verbose_name="Услуга")
    document = models.FileField("Документ", upload_to="contracts/")
    start_date = models.DateField("Дата заключения")
    end_date = models.DateField("Действует до")
    cost = models.DecimalField(
        "Сумма", max_digits=12, decimal_places=2, validators=[MinValueValidator(0)]
    )

    class Meta:
        """Настройки сортировки и названий модели контракта."""

        ordering = ["-start_date", "name"]
        verbose_name = "контракт"
        verbose_name_plural = "контракты"

    def __str__(self):
        return self.name

    def get_absolute_url(self):
        """Вернуть адрес подробной страницы контракта."""
        return reverse("contract-detail", args=[self.pk])


class Customer(models.Model):
    """Активный клиент, созданный из потенциального клиента."""

    lead = models.OneToOneField(
        Lead, on_delete=models.PROTECT, related_name="customer", verbose_name="Потенциальный клиент"
    )
    contract = models.ForeignKey(
        Contract, on_delete=models.PROTECT, related_name="customers", verbose_name="Контракт"
    )
    converted_at = models.DateTimeField("Стал активным", auto_now_add=True)

    class Meta:
        """Настройки сортировки и названий модели активного клиента."""

        ordering = ["lead__last_name", "lead__first_name"]
        verbose_name = "активный клиент"
        verbose_name_plural = "активные клиенты"

    def __str__(self):
        return str(self.lead)

    def get_absolute_url(self):
        """Вернуть адрес подробной страницы активного клиента."""
        return reverse("customer-detail", args=[self.pk])
