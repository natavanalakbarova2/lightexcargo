from django.test import TestCase
from django.urls import reverse

class CorePageTests(TestCase):
    def test_home(self):
        self.assertEqual(self.client.get(reverse("home")).status_code, 200)

    def test_services(self):
        self.assertContains(self.client.get(reverse("services")), "Air Freight")

    def test_sitemap(self):
        response = self.client.get(reverse("sitemap_xml"))
        self.assertEqual(response.status_code, 200)
        self.assertIn("application/xml", response["Content-Type"])
