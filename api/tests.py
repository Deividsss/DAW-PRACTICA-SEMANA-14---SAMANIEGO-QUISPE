from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from .models import Product


class DashboardTests(TestCase):
    def test_dashboard_displays_products_and_summary(self):
        Product.objects.create(
            nombre="Teclado",
            precio="120.00",
            stock=2,
            categoria="Accesorios",
        )

        response = self.client.get(reverse("dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Deivid Inventario")
        self.assertContains(response, "Inventario de productos")
        self.assertContains(response, "Teclado")
        self.assertEqual(response.context["inventory_value"], Decimal("240.00"))

    def test_dashboard_creates_product(self):
        response = self.client.post(
            reverse("dashboard"),
            {
                "action": "create",
                "nombre": "Mouse",
                "precio": "45.50",
                "stock": "4",
                "categoria": "Accesorios",
            },
        )

        self.assertRedirects(response, reverse("dashboard"))
        self.assertTrue(Product.objects.filter(nombre="Mouse").exists())

    def test_dashboard_rejects_non_positive_price(self):
        response = self.client.post(
            reverse("dashboard"),
            {
                "action": "create",
                "nombre": "Mouse",
                "precio": "0",
                "stock": "4",
                "categoria": "Accesorios",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "El precio debe ser mayor que 0.")
        self.assertFalse(Product.objects.exists())

    def test_dashboard_updates_and_deletes_product(self):
        product = Product.objects.create(
            nombre="Teclado",
            precio="120.00",
            stock=2,
            categoria="Accesorios",
        )

        update_response = self.client.post(
            reverse("dashboard"),
            {
                "action": "update",
                "product_id": product.pk,
                "nombre": "Teclado mecánico",
                "precio": "150.00",
                "stock": "3",
                "categoria": "Periféricos",
            },
        )
        self.assertRedirects(update_response, reverse("dashboard"))
        product.refresh_from_db()
        self.assertEqual(product.nombre, "Teclado mecánico")

        delete_response = self.client.post(
            reverse("dashboard"),
            {"action": "delete", "product_id": product.pk},
        )
        self.assertRedirects(delete_response, reverse("dashboard"))
        self.assertFalse(Product.objects.exists())
