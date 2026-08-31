from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

class AccountTests(TestCase):
    def test_register(self):
        response = self.client.post(reverse("register"), {
            "first_name": "Demo", "last_name": "User", "email": "new@example.com",
            "password1": "StrongPass2026!", "password2": "StrongPass2026!",
        })
        self.assertRedirects(response, reverse("dashboard"))
        self.assertTrue(User.objects.filter(username="new@example.com").exists())
