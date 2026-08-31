from django.test import TestCase
from django.urls import reverse
from .models import Shipment, QuoteRequest

class ShipmentTests(TestCase):
    def setUp(self):
        self.shipment = Shipment.objects.create(tracking_number="LXTEST123", origin="Shanghai, China", destination="Baku, Azerbaijan", status="in_transit")

    def test_tracking_found(self):
        response = self.client.get(reverse("tracking"), {"tracking_number": "LXTEST123"})
        self.assertContains(response, "Shanghai, China")
        self.assertContains(response, "In transit")

    def test_tracking_api(self):
        response = self.client.get(reverse("tracking_api"), {"tracking_number": "LXTEST123"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["destination"], "Baku, Azerbaijan")

    def test_quote_creation(self):
        response = self.client.post(reverse("quote"), {
            "origin": "Ningbo, China", "destination": "Poti, Georgia", "mode": "ocean",
            "cargo_type": "Machinery", "weight_kg": "5000", "volume_m3": "12",
            "full_name": "Test Client", "email": "client@example.com", "phone": "+994500000000",
            "company": "Example LLC", "details": "Ready next week",
        })
        self.assertEqual(response.status_code, 302)
        self.assertEqual(QuoteRequest.objects.count(), 1)
