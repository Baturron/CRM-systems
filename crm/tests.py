"""Автоматические проверки ролей и основных процессов CRM."""

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from advertisements.models import Advertisement
from contracts.models import Contract
from customers.models import Customer
from leads.models import Lead
from products.models import Product

User = get_user_model()


class CrmWorkflowTests(TestCase):
    """Проверить права доступа, CRUD и перевод лида в активного клиента."""

    @classmethod
    def setUpTestData(cls):
        """Подготовить роли и связанные тестовые данные."""
        cls.operator = User.objects.create_user(username="operator", password="test-pass-123")
        cls.operator.groups.add(Group.objects.get(name="Оператор"))
        cls.marketer = User.objects.create_user(username="marketer", password="test-pass-123")
        cls.marketer.groups.add(Group.objects.get(name="Маркетолог"))
        cls.manager = User.objects.create_user(username="manager", password="test-pass-123")
        cls.manager.groups.add(Group.objects.get(name="Менеджер"))
        cls.product = Product.objects.create(name="Консультация", description="Описание", cost="100.00")
        cls.advertisement = Advertisement.objects.create(
            name="Весенняя кампания",
            product=cls.product,
            channel="Поиск",
            budget="1000.00",
        )
        cls.lead = Lead.objects.create(
            first_name="Иван",
            last_name="Иванов",
            phone="+79990000000",
            email="ivan@example.com",
            advertisement=cls.advertisement,
        )
        cls.contract = Contract.objects.create(
            name="Договор 1",
            product=cls.product,
            document="contracts/contract.pdf",
            start_date="2026-01-01",
            end_date="2026-12-31",
            cost="500.00",
        )

    def test_anonymous_user_is_redirected_to_login(self):
        """Перенаправлять неавторизованных пользователей на страницу входа."""
        response = self.client.get(reverse("lead-list"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('lead-list')}")

    def test_role_permissions_restrict_crud(self):
        """Ограничивать страницы в соответствии с ролью пользователя."""
        self.client.force_login(self.operator)
        self.assertEqual(self.client.get(reverse("dashboard")).status_code, 200)
        self.assertEqual(self.client.get(reverse("lead-create")).status_code, 200)
        self.assertEqual(self.client.get(reverse("product-list")).status_code, 403)
        self.assertEqual(self.client.get(reverse("lead-edit", args=[self.lead.pk])).status_code, 403)

        self.client.force_login(self.manager)
        self.assertEqual(self.client.get(reverse("lead-list")).status_code, 200)
        self.assertEqual(self.client.get(reverse("lead-create")).status_code, 403)
        self.assertEqual(self.client.get(reverse("lead-edit", args=[self.lead.pk])).status_code, 200)

    def test_crud_pages_render_for_each_role(self):
        """Проверить доступность страниц CRUD для соответствующих ролей."""
        marketer_pages = [
            "product-list",
            "product-create",
            "product-detail",
            "product-edit",
            "product-delete",
            "advertisement-list",
            "advertisement-create",
            "advertisement-detail",
            "advertisement-edit",
            "advertisement-delete",
        ]
        operator_pages = ["lead-list", "lead-create", "lead-detail"]
        manager_pages = [
            "contract-list",
            "contract-create",
            "contract-detail",
            "contract-edit",
            "contract-delete",
        ]
        detail_ids = {
            "product-detail": self.product.pk,
            "product-edit": self.product.pk,
            "product-delete": self.product.pk,
            "advertisement-detail": self.advertisement.pk,
            "advertisement-edit": self.advertisement.pk,
            "advertisement-delete": self.advertisement.pk,
        }
        self.client.force_login(self.marketer)
        for name in marketer_pages:
            args = [detail_ids[name]] if name in detail_ids else []
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name, args=args)).status_code, 200)

        self.client.force_login(self.operator)
        for name in operator_pages:
            args = [self.lead.pk] if name not in ("lead-list", "lead-create") else []
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name, args=args)).status_code, 200)

        self.client.force_login(self.manager)
        for name in manager_pages:
            args = [self.contract.pk] if name not in ("contract-list", "contract-create") else []
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name, args=args)).status_code, 200)
        customer = Customer.objects.create(lead=self.lead, contract=self.contract)
        for name in ("customer-list", "customer-detail", "customer-edit", "customer-delete"):
            args = [customer.pk] if name != "customer-list" else []
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name, args=args)).status_code, 200)

    def test_all_preconfigured_roles_can_view_campaign_statistics(self):
        """Разрешить просмотр статистики каждой преднастроенной роли."""
        for user in (self.operator, self.marketer, self.manager):
            with self.subTest(role=user.username):
                self.client.force_login(user)
                self.assertEqual(self.client.get(reverse("advertisement-statistics")).status_code, 200)

    def test_marketer_can_start_and_complete_campaign_once(self):
        """Разрешить маркетологу запустить черновик и завершить активную кампанию."""
        self.client.force_login(self.marketer)
        start_url = reverse("advertisement-start", args=[self.advertisement.pk])
        complete_url = reverse("advertisement-complete", args=[self.advertisement.pk])

        self.assertEqual(self.client.get(start_url).status_code, 405)
        response = self.client.post(start_url)
        self.assertRedirects(response, self.advertisement.get_absolute_url())
        self.advertisement.refresh_from_db()
        self.assertEqual(self.advertisement.status, Advertisement.Status.ACTIVE)
        self.assertIsNotNone(self.advertisement.started_at)

        response = self.client.post(complete_url)
        self.assertRedirects(response, self.advertisement.get_absolute_url())
        self.advertisement.refresh_from_db()
        self.assertEqual(self.advertisement.status, Advertisement.Status.COMPLETED)
        self.assertIsNotNone(self.advertisement.completed_at)

        response = self.client.post(complete_url, follow=True)
        self.assertContains(response, "Недопустимый переход статуса")
        self.advertisement.refresh_from_db()
        self.assertEqual(self.advertisement.status, Advertisement.Status.COMPLETED)

    def test_operator_cannot_change_campaign_status(self):
        """Запретить оператору запускать кампании."""
        self.client.force_login(self.operator)
        response = self.client.post(reverse("advertisement-start", args=[self.advertisement.pk]))
        self.assertEqual(response.status_code, 403)
        self.advertisement.refresh_from_db()
        self.assertEqual(self.advertisement.status, Advertisement.Status.DRAFT)

    def test_manager_converts_lead_and_statistics_include_contract_revenue(self):
        """Проверить конвертацию лида и расчёт выручки кампании."""
        self.client.force_login(self.manager)
        response = self.client.get(reverse("customer-create", args=[self.lead.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context["form"].fields["lead"].disabled)

        response = self.client.post(
            reverse("customer-create", args=[self.lead.pk]),
            {"contract": self.contract.pk},
        )
        self.assertRedirects(response, reverse("customer-detail", args=[Customer.objects.get().pk]))
        self.assertEqual(Customer.objects.count(), 1)
        self.assertEqual(self.client.get(reverse("customer-create", args=[self.lead.pk])).status_code, 404)

        response = self.client.get(reverse("advertisement-statistics"))
        self.assertContains(response, "Потенциальных клиентов: 1")
        self.assertContains(response, "Активных клиентов: 1")
        self.assertContains(response, "0,50")
        self.assertEqual(response.context["ads"][0].revenue, Decimal("500.00"))

    def test_preconfigured_groups_have_expected_permissions(self):
        """Убедиться, что группы получили основные разрешения."""
        self.assertTrue(self.operator.has_perm("leads.add_lead"))
        self.assertFalse(self.operator.has_perm("leads.change_lead"))
        self.assertTrue(self.operator.has_perm("advertisements.view_campaign_statistics"))
        self.assertTrue(self.marketer.has_perm("products.add_product"))
        self.assertTrue(self.marketer.has_perm("advertisements.change_advertisement"))
        self.assertTrue(self.manager.has_perm("leads.change_lead"))
        self.assertTrue(self.manager.has_perm("customers.add_customer"))
        self.assertTrue(self.manager.has_perm("advertisements.view_campaign_statistics"))
