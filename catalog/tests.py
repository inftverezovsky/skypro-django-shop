from django.core import mail
from django.test import Client, TestCase
from django.urls import reverse


class ShopTests(TestCase):
    def test_home(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "catalog/home.html")
        self.assertContains(response, "Листок")
        self.assertContains(response, "bootstrap.min.css")
        self.assertContains(response, 'href="/contacts/"')
        self.assertEqual(reverse("catalog:home"), "/")

    def test_contacts(self):
        response = self.client.get("/contacts/")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "catalog/contacts.html")
        self.assertEqual(reverse("catalog:contacts"), "/contacts/")
        self.assertContains(response, "csrfmiddlewaretoken")
        self.assertContains(response, 'href="/"')
        for field in ("name", "email", "message"):
            self.assertContains(response, f'name="{field}"')

    def test_valid_feedback_is_sent_once(self):
        data = {"name": "Анна", "email": "anna@example.org", "message": "Есть бумага А3?"}
        response = self.client.post("/contacts/", data, follow=True)
        self.assertRedirects(response, "/contacts/")
        self.assertContains(response, "Сообщение отправлено")
        self.assertNotContains(self.client.get("/contacts/"), "Сообщение отправлено")
        self.assertEqual(len(mail.outbox), 1)
        for value in data.values():
            self.assertIn(value, mail.outbox[0].body)

    def test_invalid_feedback_is_not_sent(self):
        data = {"name": "   ", "email": "нет", "message": ""}
        response = self.client.post("/contacts/", data)
        self.assertEqual(set(response.context["form"].errors), set(data))
        self.assertNotContains(response, "Сообщение отправлено")
        self.assertEqual(len(mail.outbox), 0)

    def test_post_requires_csrf_token(self):
        response = Client(enforce_csrf_checks=True).post("/contacts/", {})
        self.assertEqual(response.status_code, 403)
