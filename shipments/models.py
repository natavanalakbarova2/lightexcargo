import secrets
import uuid

from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class Shipment(models.Model):
    MODE_CHOICES = [
        ("air", "Air Freight"), ("ocean", "Ocean Freight"), ("road", "Road Freight"),
        ("rail", "Rail Freight"), ("multi", "Multimodal"),
    ]
    STATUS_CHOICES = [
        ("booked", "Booked"), ("picked_up", "Picked up"), ("in_transit", "In transit"),
        ("customs", "Customs clearance"), ("out_for_delivery", "Out for delivery"),
        ("delivered", "Delivered"), ("exception", "Exception"), ("cancelled", "Cancelled"),
    ]
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="shipments")
    tracking_number = models.CharField(max_length=60, unique=True, db_index=True)
    external_reference = models.CharField(max_length=80, blank=True, db_index=True)
    customer_reference = models.CharField(max_length=80, blank=True)
    mode = models.CharField(max_length=12, choices=MODE_CHOICES, default="air")
    origin = models.CharField(max_length=120)
    destination = models.CharField(max_length=120)
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="booked", db_index=True)
    carrier = models.CharField(max_length=120, blank=True)
    vessel_flight_train = models.CharField(max_length=120, blank=True)
    incoterm = models.CharField(max_length=12, blank=True)
    departure_at = models.DateTimeField(null=True, blank=True)
    eta = models.DateTimeField(null=True, blank=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    pieces = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    weight_kg = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    volume_m3 = models.DecimalField(max_digits=12, decimal_places=3, null=True, blank=True, validators=[MinValueValidator(0)])
    cargo_description = models.CharField(max_length=220, blank=True)
    current_location = models.CharField(max_length=150, blank=True)
    is_public_tracking_enabled = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "-created_at"]),
            models.Index(fields=["user", "-created_at"]),
        ]

    @property
    def progress_percent(self):
        order = {
            "booked": 10, "picked_up": 25, "in_transit": 50, "customs": 70,
            "out_for_delivery": 88, "delivered": 100, "exception": 50, "cancelled": 0,
        }
        return order.get(self.status, 0)

    def __str__(self):
        return self.tracking_number


class ShipmentEvent(models.Model):
    EVENT_TYPES = [
        ("info", "Information"), ("movement", "Movement"), ("customs", "Customs"),
        ("delivery", "Delivery"), ("exception", "Exception"),
    ]
    shipment = models.ForeignKey(Shipment, on_delete=models.CASCADE, related_name="events")
    event_type = models.CharField(max_length=16, choices=EVENT_TYPES, default="movement")
    status = models.CharField(max_length=100)
    location = models.CharField(max_length=150, blank=True)
    description = models.CharField(max_length=400, blank=True)
    occurred_at = models.DateTimeField(default=timezone.now, db_index=True)
    is_customer_visible = models.BooleanField(default=True)

    class Meta:
        ordering = ["-occurred_at", "-id"]
        indexes = [models.Index(fields=["shipment", "-occurred_at"])]

    def __str__(self):
        return f"{self.shipment.tracking_number} — {self.status}"


class ShipmentDocument(models.Model):
    DOCUMENT_TYPES = [
        ("invoice", "Commercial invoice"), ("packing_list", "Packing list"), ("awb", "Air waybill"),
        ("bl", "Bill of lading"), ("cmr", "CMR"), ("customs", "Customs document"), ("other", "Other"),
    ]
    shipment = models.ForeignKey(Shipment, on_delete=models.CASCADE, related_name="documents")
    document_type = models.CharField(max_length=20, choices=DOCUMENT_TYPES, default="other")
    title = models.CharField(max_length=160)
    file = models.FileField(upload_to="shipment_documents/%Y/%m/")
    is_customer_visible = models.BooleanField(default=True)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-uploaded_at"]

    def __str__(self):
        return f"{self.shipment.tracking_number} — {self.title}"


class QuoteRequest(models.Model):
    MODE_CHOICES = [
        ("air", "Air Freight"), ("ocean", "Ocean Freight"), ("road", "Road Freight"),
        ("rail", "Rail Freight"), ("multi", "Multimodal / Unsure"),
    ]
    STATUS_CHOICES = [
        ("new", "New"), ("reviewing", "Reviewing"), ("quoted", "Quoted"),
        ("won", "Won"), ("lost", "Lost"), ("expired", "Expired"),
    ]
    LOAD_CHOICES = [("general", "General cargo"), ("pallet", "Palletized"), ("fcl", "Full container"), ("lcl", "LCL"), ("project", "Project / oversized")]
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name="quote_requests")
    reference = models.CharField(max_length=32, unique=True, blank=True, db_index=True)
    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    origin = models.CharField(max_length=120)
    destination = models.CharField(max_length=120)
    pickup_address = models.CharField(max_length=220, blank=True)
    delivery_address = models.CharField(max_length=220, blank=True)
    mode = models.CharField(max_length=12, choices=MODE_CHOICES, default="multi")
    load_type = models.CharField(max_length=16, choices=LOAD_CHOICES, default="general")
    cargo_type = models.CharField(max_length=120, default="General Cargo")
    hs_code = models.CharField(max_length=20, blank=True)
    incoterm = models.CharField(max_length=12, blank=True)
    ready_date = models.DateField(null=True, blank=True)
    pieces = models.PositiveIntegerField(default=1, validators=[MinValueValidator(1)])
    weight_kg = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    volume_m3 = models.DecimalField(max_digits=12, decimal_places=3, null=True, blank=True, validators=[MinValueValidator(0)])
    length_cm = models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    width_cm = models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    height_cm = models.DecimalField(max_digits=9, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    is_dangerous_goods = models.BooleanField(default=False)
    is_temperature_controlled = models.BooleanField(default=False)
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=50)
    company = models.CharField(max_length=160, blank=True)
    details = models.TextField(blank=True)
    consent = models.BooleanField(default=False)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default="new", db_index=True)
    quoted_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True, validators=[MinValueValidator(0)])
    quoted_currency = models.CharField(max_length=3, default="USD")
    quote_valid_until = models.DateField(null=True, blank=True)
    public_notes = models.TextField(blank=True)
    internal_notes = models.TextField(blank=True)
    source_page = models.CharField(max_length=220, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "-created_at"]),
            models.Index(fields=["user", "-created_at"]),
        ]

    def save(self, *args, **kwargs):
        if not self.reference:
            self.reference = f"LQ{timezone.now():%y%m%d}{secrets.token_hex(5).upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return self.reference or "New quote"
