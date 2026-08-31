from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from core.content import ROUTES, SERVICES
from core.models import Service, TradeRoute
from shipments.models import QuoteRequest, Shipment, ShipmentEvent

class Command(BaseCommand):
    help = "Create default website content and safe demo operational data"

    def handle(self, *args, **options):
        for i, s in enumerate(SERVICES):
            Service.objects.update_or_create(slug=s["slug"], defaults={
                "name": s["name"], "short_description": s["short"], "description": s["description"],
                "icon": s["icon"], "sort_order": i, "is_active": True,
            })
        for r in ROUTES:
            TradeRoute.objects.update_or_create(slug=r["slug"], defaults={
                "name": f"{r['origin']} to {r['destination']}", "origin": r["origin"],
                "destination": r["destination"], "summary": r["summary"], "is_featured": True, "is_active": True,
            })
        user, created = User.objects.get_or_create(username="demo@lightexcargo.com", defaults={"email": "demo@lightexcargo.com", "first_name": "Demo", "last_name": "Client"})
        if created:
            user.set_password("DemoCargo2026!")
            user.save()
        shipment, _ = Shipment.objects.get_or_create(tracking_number="LX2026000001", defaults={
            "user": user, "external_reference": "AWB-DEMO-260001", "mode": "rail", "origin": "Shanghai, China",
            "destination": "Baku, Azerbaijan", "status": "in_transit", "eta": timezone.now() + timedelta(days=9),
            "pieces": 8, "weight_kg": 1260,
        })
        if not shipment.events.exists():
            ShipmentEvent.objects.create(shipment=shipment, status="Booking confirmed", location="Shanghai, China", description="Shipment accepted for transport", occurred_at=timezone.now() - timedelta(days=3))
            ShipmentEvent.objects.create(shipment=shipment, status="Departed origin hub", location="Xi'an, China", description="Rail departure confirmed", occurred_at=timezone.now() - timedelta(days=1))
        self.stdout.write(self.style.SUCCESS("Lightex demo data created/updated."))
