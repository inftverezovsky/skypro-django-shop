from decimal import Decimal
from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from PIL import Image

from .forms import ProductForm
from .models import Category, Product


class StorefrontTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(name="Ежедневники")

    def test_detail(self):
        product = Product.objects.create(
            name="Неделя", description="С датами. " * 12 + "Последняя строка.",
            category=self.category, image="products/week.png", price="432.10",
        )
        path = f"/products/{product.pk}/"
        response = self.client.get(path)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(reverse("catalog:product_detail", args=[product.pk]), path)
        self.assertEqual(response.context["product"], product)
        self.assertTemplateUsed(response, "catalog/product_detail.html")
        for value in (product.name, product.description, product.image.url, self.category.name,
                      "432,10", "Добавлен", "Обновлён", 'href="/"'):
            self.assertContains(response, value)
        self.assertEqual(self.client.get("/products/99999/").status_code, 404)

    def test_shelf(self):
        first = Product.objects.create(
            name="Недатированный", category=self.category, description="Я" * 101,
            image="products/planner.png", price=230,
        )
        second = Product.objects.create(name="Датированный", category=self.category, price=180)
        response = self.client.get("/")
        for product in (first, second):
            self.assertContains(response, product.name)
            self.assertContains(response, f'href="/products/{product.pk}/"')
        self.assertContains(response, first.image.url)
        self.assertContains(response, "Я" * 99 + "…")
        self.assertNotContains(response, first.description)
        self.assertContains(response, "/static/catalog/paper.svg")
        page = self.client.get(f"/products/{second.pk}/")
        self.assertContains(page, "/static/catalog/paper.svg")
        self.assertContains(page, "На витрину")

    def test_shared_layout(self):
        product = Product.objects.create(name="День", category=self.category, price=180)
        for path in ("/", "/contacts/", f"/products/{product.pk}/"):
            with self.subTest(path=path):
                page = self.client.get(path)
                self.assertTemplateUsed(page, "catalog/base.html")
                self.assertTemplateUsed(page, "catalog/menu.html")
                self.assertContains(page, "<footer")
                self.assertContains(page, 'href="/contacts/"')

    def test_pagination(self):
        for number in range(7):
            Product.objects.create(name=f"День {number}", category=self.category, price=180)
        first = self.client.get("/")
        self.assertContains(first, "День 6")
        self.assertNotContains(first, "День 3")
        self.assertContains(first, 'href="?page=2"')
        middle = self.client.get("/?page=2")
        self.assertContains(middle, 'href="?page=1"')
        self.assertContains(middle, 'href="?page=3"')
        self.assertContains(middle, "День 3")
        self.assertNotContains(middle, "День 0")
        last = self.client.get("/?page=3")
        self.assertContains(last, "День 0")
        self.assertNotContains(last, 'href="?page=4"')
        self.assertContains(self.client.get("/?page=abc"), "День 6")
        self.assertContains(self.client.get("/?page=999"), "День 0")

    @override_settings(STORAGES={"default": {"BACKEND": "django.core.files.storage.InMemoryStorage"},
                                 "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"}})
    def test_create_product(self):
        path = "/products/add/"
        form_page = self.client.get(path)
        self.assertEqual(form_page.status_code, 200)
        self.assertTemplateUsed(form_page, "catalog/menu.html")
        self.assertContains(form_page, 'enctype="multipart/form-data"')
        self.assertContains(self.client.get("/"), f'href="{path}"')
        picture = BytesIO()
        Image.new("RGB", (6, 8), "green").save(picture, "PNG")
        data = {
            "name": "  Весна  ", "category": self.category.pk, "description": "Для заметок",
            "price": "199.90", "image": SimpleUploadedFile("spring.png", picture.getvalue(), "image/png"),
        }
        response = self.client.post(path, data, follow=True)
        product = Product.objects.get()
        self.assertRedirects(response, f"/products/{product.pk}/")
        self.assertEqual(product.price, Decimal("199.90"))
        self.assertEqual(product.category, self.category)
        self.assertEqual(product.name, "Весна")
        self.assertEqual(product.image.read(), picture.getvalue())
        self.assertContains(response, product.image.url)
        self.assertContains(response, "Для заметок")

    def test_invalid_product(self):
        path = "/products/add/"
        self.assertEqual(Client(enforce_csrf_checks=True).post(path, {}).status_code, 403)
        response = self.client.post(path, {
            "name": "   ", "price": "-10", "category": 9999, "description": "  ",
            "image": SimpleUploadedFile("fake.png", b"not an image", "image/png"),
        })
        self.assertEqual(set(response.context["form"].errors), {
            "name", "category", "description", "price", "image",
        })
        self.assertContains(response, 'role="alert"', count=5)
        empty = self.client.post(path, {})
        self.assertEqual(len(empty.context["form"].errors), 5)
        self.assertFalse(Product.objects.exists())

    def test_upload_limits(self):
        picture = BytesIO()
        Image.new("RGB", (6, 8), "blue").save(picture, "PNG")
        data = {"name": "Тетрадь", "category": self.category.pk, "description": "Клетка", "price": 25}
        for name, content in (
            ("cover.jpg", picture.getvalue()),
            ("large.png", picture.getvalue() + bytes(5 * 1024 * 1024)),
        ):
            with self.subTest(name=name):
                form = ProductForm(data, {"image": SimpleUploadedFile(name, content, "image/png")})
                self.assertFalse(form.is_valid())
                self.assertEqual(list(form.errors), ["image"])
