from io import StringIO
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from .models import Category, Contact, Product


class CatalogTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="Бумага")

    def test_latest_five(self):
        for number in range(6):
            Product.objects.create(name=f"Лист {number}", price=10, category=self.category)
        with patch("sys.stdout", new_callable=StringIO) as out:
            self.client.get("/")
        self.assertEqual(out.getvalue().splitlines(), [f"Лист {n}" for n in range(5, 0, -1)])

    def test_admin_contact_is_visible(self):
        user = get_user_model().objects.create_superuser(username="editor")
        self.client.force_login(user)
        data = {"address": "Лесная, 1", "email": "office@example.org", "phone": "+7 000 000-00-00"}
        result = self.client.post(reverse("admin:catalog_contact_add"), data)
        self.assertEqual(result.status_code, 302)
        self.client.logout()
        page = self.client.get("/contacts/")
        for value in data.values():
            self.assertContains(page, value)

    def test_catalog_reload(self):
        contact = Contact.objects.create(email="hello@example.org")
        Product.objects.create(name="Старая позиция", price=1, category=self.category)
        for _ in range(2):
            call_command("load_catalog", stdout=StringIO())
            self.assertEqual(Category.objects.count(), 3)
            self.assertEqual(Product.objects.count(), 6)
            self.assertFalse(Product.objects.filter(name="Старая позиция").exists())
            self.assertTrue(Contact.objects.filter(pk=contact.pk).exists())
            self.assertEqual(Product.objects.filter(category__name="Блокноты").count(), 2)
