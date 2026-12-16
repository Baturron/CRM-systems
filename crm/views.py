"""Представления для страниц CRM с проверкой аутентификации и разрешений."""

from decimal import Decimal
from functools import cached_property

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.db import transaction
from django.db.models import Count, DecimalField, Sum, Value
from django.db.models.deletion import ProtectedError
from django.db.models.functions import Coalesce
from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.urls import reverse_lazy
from django.utils import timezone
from django.views import View
from django.views.generic import CreateView, DeleteView, DetailView, ListView, TemplateView, UpdateView

from advertisements.models import Advertisement
from contracts.models import Contract
from customers.models import Customer
from leads.models import Lead
from products.models import Product

from .forms import AdvertisementForm, ContractForm, CustomerForm, LeadForm, ProductForm


class DashboardView(LoginRequiredMixin, TemplateView):
    """Показать сводные показатели на главной странице."""

    template_name = "users/index.html"

    def get_context_data(self, **kwargs):
        """Добавить в контекст количество записей по основным разделам."""
        context = super().get_context_data(**kwargs)
        context.update(
            products_count=Product.objects.count(),
            advertisements_count=Advertisement.objects.count(),
            leads_count=Lead.objects.count(),
            customers_count=Customer.objects.count(),
        )
        return context


class CrmListView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    """Базовое представление списка с проверкой входа и разрешений."""

    paginate_by = 25


class CrmCreateView(LoginRequiredMixin, PermissionRequiredMixin, CreateView):
    """Базовое представление создания записи CRM."""


class CrmDetailView(LoginRequiredMixin, PermissionRequiredMixin, DetailView):
    """Базовое представление подробной страницы записи CRM."""


class CrmUpdateView(LoginRequiredMixin, PermissionRequiredMixin, UpdateView):
    """Базовое представление редактирования записи CRM."""


class CrmDeleteView(LoginRequiredMixin, PermissionRequiredMixin, DeleteView):
    """Базовое удаление с сообщением при наличии связанных записей."""

    def form_valid(self, form):
        """Удалить объект или показать ошибку при защищённых связях."""
        try:
            return super().form_valid(form)
        except ProtectedError:
            messages.error(self.request, "Нельзя удалить запись: с ней связаны другие данные CRM.")
            return HttpResponseRedirect(self.get_success_url())


class ProductListView(CrmListView):
    """Показать список услуг."""

    model = Product
    context_object_name = "products"
    template_name = "products/products-list.html"
    permission_required = "products.view_product"


class ProductCreateView(CrmCreateView):
    """Создать новую услугу."""

    model = Product
    form_class = ProductForm
    template_name = "products/products-create.html"
    permission_required = "products.add_product"


class ProductDetailView(CrmDetailView):
    """Показать подробные сведения об услуге."""

    model = Product
    template_name = "products/products-detail.html"
    permission_required = "products.view_product"


class ProductUpdateView(CrmUpdateView):
    """Изменить существующую услугу."""

    model = Product
    form_class = ProductForm
    template_name = "products/products-edit.html"
    permission_required = "products.change_product"


class ProductDeleteView(CrmDeleteView):
    """Подтвердить удаление услуги."""

    model = Product
    template_name = "products/products-delete.html"
    success_url = reverse_lazy("product-list")
    permission_required = "products.delete_product"


class AdvertisementListView(CrmListView):
    """Показать список рекламных кампаний."""

    model = Advertisement
    context_object_name = "ads"
    template_name = "ads/ads-list.html"
    permission_required = "advertisements.view_advertisement"
    queryset = Advertisement.objects.select_related("product")


class AdvertisementCreateView(CrmCreateView):
    """Создать рекламную кампанию."""

    model = Advertisement
    form_class = AdvertisementForm
    template_name = "ads/ads-create.html"
    permission_required = "advertisements.add_advertisement"


class AdvertisementDetailView(CrmDetailView):
    """Показать подробные сведения о рекламной кампании."""

    model = Advertisement
    template_name = "ads/ads-detail.html"
    permission_required = "advertisements.view_advertisement"
    queryset = Advertisement.objects.select_related("product")


class AdvertisementUpdateView(CrmUpdateView):
    """Изменить рекламную кампанию."""

    model = Advertisement
    form_class = AdvertisementForm
    template_name = "ads/ads-edit.html"
    permission_required = "advertisements.change_advertisement"


class AdvertisementDeleteView(CrmDeleteView):
    """Подтвердить удаление рекламной кампании."""

    model = Advertisement
    template_name = "ads/ads-delete.html"
    success_url = reverse_lazy("advertisement-list")
    permission_required = "advertisements.delete_advertisement"


class AdvertisementTransitionView(LoginRequiredMixin, PermissionRequiredMixin, View):
    """Запустить кампанию или завершить её допустимым переходом статуса."""

    permission_required = "advertisements.change_advertisement"
    transition = None

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        """Изменить статус кампании и сохранить время перехода."""
        advertisement = get_object_or_404(
            Advertisement.objects.select_for_update(),
            pk=kwargs["pk"],
        )
        if self.transition == "start" and advertisement.status == Advertisement.Status.DRAFT:
            advertisement.status = Advertisement.Status.ACTIVE
            advertisement.started_at = timezone.now()
            message = "Рекламная кампания запущена."
        elif self.transition == "complete" and advertisement.status == Advertisement.Status.ACTIVE:
            advertisement.status = Advertisement.Status.COMPLETED
            advertisement.completed_at = timezone.now()
            message = "Рекламная кампания завершена."
        else:
            messages.error(request, "Недопустимый переход статуса рекламной кампании.")
            return HttpResponseRedirect(advertisement.get_absolute_url())

        advertisement.save(update_fields=["status", "started_at", "completed_at"])
        messages.success(request, message)
        return HttpResponseRedirect(advertisement.get_absolute_url())


class AdvertisementStatisticsView(LoginRequiredMixin, PermissionRequiredMixin, ListView):
    """Рассчитать и показать показатели рекламных кампаний."""

    model = Advertisement
    context_object_name = "ads"
    template_name = "ads/ads-statistic.html"
    permission_required = "advertisements.view_campaign_statistics"

    def get_queryset(self):
        """Подсчитать лиды, клиентов, продажи и доход к бюджету."""
        queryset = Advertisement.objects.select_related("product").annotate(
            leads_count=Count("leads", distinct=True),
            customers_count=Count("leads__customer", distinct=True),
            revenue=Coalesce(
                Sum("leads__customer__contract__cost"),
                Value(Decimal("0")),
                output_field=DecimalField(max_digits=14, decimal_places=2),
            ),
        )
        for advertisement in queryset:
            advertisement.profit = (
                advertisement.revenue / advertisement.budget if advertisement.budget else None
            )
        return queryset


class LeadListView(CrmListView):
    """Показать список потенциальных клиентов."""

    model = Lead
    context_object_name = "leads"
    template_name = "leads/leads-list.html"
    permission_required = "leads.view_lead"
    queryset = Lead.objects.select_related("advertisement")


class LeadCreateView(CrmCreateView):
    """Создать потенциального клиента."""

    model = Lead
    form_class = LeadForm
    template_name = "leads/leads-create.html"
    permission_required = "leads.add_lead"


class LeadDetailView(CrmDetailView):
    """Показать подробные сведения о потенциальном клиенте."""

    model = Lead
    template_name = "leads/leads-detail.html"
    permission_required = "leads.view_lead"
    queryset = Lead.objects.select_related("advertisement")


class LeadUpdateView(CrmUpdateView):
    """Изменить данные потенциального клиента."""

    model = Lead
    form_class = LeadForm
    template_name = "leads/leads-edit.html"
    permission_required = "leads.change_lead"


class LeadDeleteView(CrmDeleteView):
    """Подтвердить удаление потенциального клиента."""

    model = Lead
    template_name = "leads/leads-delete.html"
    success_url = reverse_lazy("lead-list")
    permission_required = "leads.delete_lead"


class ContractListView(CrmListView):
    """Показать список контрактов."""

    model = Contract
    context_object_name = "contracts"
    template_name = "contracts/contracts-list.html"
    permission_required = "contracts.view_contract"
    queryset = Contract.objects.select_related("product")


class ContractCreateView(CrmCreateView):
    """Создать контракт и загрузить его документ."""

    model = Contract
    form_class = ContractForm
    template_name = "contracts/contracts-create.html"
    permission_required = "contracts.add_contract"


class ContractDetailView(CrmDetailView):
    """Показать подробные сведения о контракте."""

    model = Contract
    template_name = "contracts/contracts-detail.html"
    permission_required = "contracts.view_contract"
    queryset = Contract.objects.select_related("product")


class ContractUpdateView(CrmUpdateView):
    """Изменить контракт."""

    model = Contract
    form_class = ContractForm
    template_name = "contracts/contracts-edit.html"
    permission_required = "contracts.change_contract"


class ContractDeleteView(CrmDeleteView):
    """Подтвердить удаление контракта."""

    model = Contract
    template_name = "contracts/contracts-delete.html"
    success_url = reverse_lazy("contract-list")
    permission_required = "contracts.delete_contract"


class CustomerListView(CrmListView):
    """Показать список активных клиентов."""

    model = Customer
    context_object_name = "customers"
    template_name = "customers/customers-list.html"
    permission_required = "customers.view_customer"
    queryset = Customer.objects.select_related("lead", "contract")


class CustomerCreateView(CrmCreateView):
    """Перевести выбранного потенциального клиента в активные."""

    model = Customer
    form_class = CustomerForm
    template_name = "customers/customers-create.html"
    permission_required = "customers.add_customer"

    @cached_property
    def lead(self):
        """Получить ещё не конвертированного потенциального клиента."""
        return get_object_or_404(
            Lead.objects.exclude(customer__isnull=False),
            pk=self.kwargs["lead_id"],
        )

    def get_form(self, form_class=None):
        """Зафиксировать выбранного лида в форме конвертации."""
        form = super().get_form(form_class)
        lead = self.lead
        form.fields["lead"].queryset = Lead.objects.filter(pk=lead.pk)
        form.fields["lead"].initial = lead
        form.fields["lead"].disabled = True
        return form

    def get_context_data(self, **kwargs):
        """Добавить идентификатор лида для отправки формы."""
        context = super().get_context_data(**kwargs)
        context["lead_id"] = self.lead.pk
        return context


class CustomerDetailView(CrmDetailView):
    """Показать сведения об активном клиенте и его контракте."""

    model = Customer
    template_name = "customers/customers-detail.html"
    permission_required = "customers.view_customer"
    queryset = Customer.objects.select_related("lead", "contract")


class CustomerUpdateView(CrmUpdateView):
    """Изменить связь активного клиента с лидом или контрактом."""

    model = Customer
    form_class = CustomerForm
    template_name = "customers/customers-edit.html"
    permission_required = "customers.change_customer"
    queryset = Customer.objects.select_related("lead")


class CustomerDeleteView(CrmDeleteView):
    """Подтвердить удаление активного клиента."""

    model = Customer
    template_name = "customers/customers-delete.html"
    success_url = reverse_lazy("customer-list")
    permission_required = "customers.delete_customer"
