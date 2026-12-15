"""Формы для создания и редактирования объектов CRM."""

from django import forms

from advertisements.models import Advertisement
from contracts.models import Contract
from customers.models import Customer
from leads.models import Lead
from products.models import Product


class ProductForm(forms.ModelForm):
    """Форма сведений об услуге."""

    class Meta:
        """Поля услуги, отображаемые в форме."""

        model = Product
        fields = ["name", "description", "cost"]
        widgets = {"description": forms.Textarea(attrs={"rows": 4})}


class AdvertisementForm(forms.ModelForm):
    """Форма рекламной кампании."""

    class Meta:
        """Поля рекламной кампании, отображаемые в форме."""

        model = Advertisement
        fields = ["name", "product", "channel", "budget"]


class LeadForm(forms.ModelForm):
    """Форма контактных данных потенциального клиента."""

    class Meta:
        """Поля потенциального клиента, отображаемые в форме."""

        model = Lead
        fields = ["first_name", "last_name", "middle_name", "phone", "email", "advertisement"]


class ContractForm(forms.ModelForm):
    """Форма контракта с проверкой дат его действия."""

    class Meta:
        """Поля контракта и HTML-виджеты дат."""

        model = Contract
        fields = ["name", "product", "document", "start_date", "end_date", "cost"]
        widgets = {
            "start_date": forms.DateInput(attrs={"type": "date"}),
            "end_date": forms.DateInput(attrs={"type": "date"}),
        }

    def clean(self):
        """Проверить, что дата окончания не предшествует дате заключения."""
        cleaned_data = super().clean()
        start_date = cleaned_data.get("start_date")
        end_date = cleaned_data.get("end_date")
        if start_date and end_date and end_date < start_date:
            self.add_error("end_date", "Дата окончания не может быть раньше даты заключения.")
        return cleaned_data


class CustomerForm(forms.ModelForm):
    """Форма перевода потенциального клиента в активного."""

    class Meta:
        """Поля, связывающие клиента с потенциальным клиентом и контрактом."""

        model = Customer
        fields = ["lead", "contract"]

    def __init__(self, *args, **kwargs):
        """Оставить в выборе только ещё не переведённых потенциальных клиентов."""
        super().__init__(*args, **kwargs)
        converted_ids = Customer.objects.values_list("lead_id", flat=True)
        queryset = Lead.objects.exclude(pk__in=converted_ids)
        if self.instance.pk:
            queryset = Lead.objects.filter(pk=self.instance.lead_id) | queryset
        self.fields["lead"].queryset = queryset.distinct()
