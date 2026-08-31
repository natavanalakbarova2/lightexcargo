import uuid
import django.core.validators
import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(
            name="Shipment",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("tracking_number", models.CharField(db_index=True, max_length=60, unique=True)), ("external_reference", models.CharField(blank=True, db_index=True, max_length=80)), ("customer_reference", models.CharField(blank=True, max_length=80)),
                ("mode", models.CharField(choices=[("air", "Air Freight"), ("ocean", "Ocean Freight"), ("road", "Road Freight"), ("rail", "Rail Freight"), ("multi", "Multimodal")], default="air", max_length=12)),
                ("origin", models.CharField(max_length=120)), ("destination", models.CharField(max_length=120)),
                ("status", models.CharField(choices=[("booked", "Booked"), ("picked_up", "Picked up"), ("in_transit", "In transit"), ("customs", "Customs clearance"), ("out_for_delivery", "Out for delivery"), ("delivered", "Delivered"), ("exception", "Exception"), ("cancelled", "Cancelled")], db_index=True, default="booked", max_length=24)),
                ("carrier", models.CharField(blank=True, max_length=120)), ("vessel_flight_train", models.CharField(blank=True, max_length=120)), ("incoterm", models.CharField(blank=True, max_length=12)),
                ("departure_at", models.DateTimeField(blank=True, null=True)), ("eta", models.DateTimeField(blank=True, null=True)), ("delivered_at", models.DateTimeField(blank=True, null=True)),
                ("pieces", models.PositiveIntegerField(default=1, validators=[django.core.validators.MinValueValidator(1)])), ("weight_kg", models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True, validators=[django.core.validators.MinValueValidator(0)])), ("volume_m3", models.DecimalField(blank=True, decimal_places=3, max_digits=12, null=True, validators=[django.core.validators.MinValueValidator(0)])),
                ("cargo_description", models.CharField(blank=True, max_length=220)), ("current_location", models.CharField(blank=True, max_length=150)), ("is_public_tracking_enabled", models.BooleanField(default=True)), ("notes", models.TextField(blank=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)), ("updated_at", models.DateTimeField(auto_now=True)),
                ("user", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="shipments", to=settings.AUTH_USER_MODEL)),
            ], options={"ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="QuoteRequest",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("reference", models.CharField(blank=True, db_index=True, max_length=32, unique=True)), ("public_id", models.UUIDField(default=uuid.uuid4, editable=False, unique=True)),
                ("origin", models.CharField(max_length=120)), ("destination", models.CharField(max_length=120)), ("pickup_address", models.CharField(blank=True, max_length=220)), ("delivery_address", models.CharField(blank=True, max_length=220)),
                ("mode", models.CharField(choices=[("air", "Air Freight"), ("ocean", "Ocean Freight"), ("road", "Road Freight"), ("rail", "Rail Freight"), ("multi", "Multimodal / Unsure")], default="multi", max_length=12)),
                ("load_type", models.CharField(choices=[("general", "General cargo"), ("pallet", "Palletized"), ("fcl", "Full container"), ("lcl", "LCL"), ("project", "Project / oversized")], default="general", max_length=16)),
                ("cargo_type", models.CharField(default="General Cargo", max_length=120)), ("hs_code", models.CharField(blank=True, max_length=20)), ("incoterm", models.CharField(blank=True, max_length=12)), ("ready_date", models.DateField(blank=True, null=True)),
                ("pieces", models.PositiveIntegerField(default=1, validators=[django.core.validators.MinValueValidator(1)])), ("weight_kg", models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True, validators=[django.core.validators.MinValueValidator(0)])), ("volume_m3", models.DecimalField(blank=True, decimal_places=3, max_digits=12, null=True, validators=[django.core.validators.MinValueValidator(0)])),
                ("length_cm", models.DecimalField(blank=True, decimal_places=2, max_digits=9, null=True, validators=[django.core.validators.MinValueValidator(0)])), ("width_cm", models.DecimalField(blank=True, decimal_places=2, max_digits=9, null=True, validators=[django.core.validators.MinValueValidator(0)])), ("height_cm", models.DecimalField(blank=True, decimal_places=2, max_digits=9, null=True, validators=[django.core.validators.MinValueValidator(0)])),
                ("is_dangerous_goods", models.BooleanField(default=False)), ("is_temperature_controlled", models.BooleanField(default=False)),
                ("full_name", models.CharField(max_length=120)), ("email", models.EmailField(max_length=254)), ("phone", models.CharField(max_length=50)), ("company", models.CharField(blank=True, max_length=160)), ("details", models.TextField(blank=True)), ("consent", models.BooleanField(default=False)),
                ("status", models.CharField(choices=[("new", "New"), ("reviewing", "Reviewing"), ("quoted", "Quoted"), ("won", "Won"), ("lost", "Lost"), ("expired", "Expired")], db_index=True, default="new", max_length=16)),
                ("quoted_price", models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True, validators=[django.core.validators.MinValueValidator(0)])), ("quoted_currency", models.CharField(default="USD", max_length=3)), ("quote_valid_until", models.DateField(blank=True, null=True)), ("public_notes", models.TextField(blank=True)), ("internal_notes", models.TextField(blank=True)), ("source_page", models.CharField(blank=True, max_length=220)),
                ("created_at", models.DateTimeField(auto_now_add=True)), ("updated_at", models.DateTimeField(auto_now=True)),
                ("user", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="quote_requests", to=settings.AUTH_USER_MODEL)),
            ], options={"ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="ShipmentEvent",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("event_type", models.CharField(choices=[("info", "Information"), ("movement", "Movement"), ("customs", "Customs"), ("delivery", "Delivery"), ("exception", "Exception")], default="movement", max_length=16)),
                ("status", models.CharField(max_length=100)), ("location", models.CharField(blank=True, max_length=150)), ("description", models.CharField(blank=True, max_length=400)), ("occurred_at", models.DateTimeField(db_index=True, default=django.utils.timezone.now)), ("is_customer_visible", models.BooleanField(default=True)),
                ("shipment", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="events", to="shipments.shipment")),
            ], options={"ordering": ["-occurred_at", "-id"]},
        ),
        migrations.CreateModel(
            name="ShipmentDocument",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("document_type", models.CharField(choices=[("invoice", "Commercial invoice"), ("packing_list", "Packing list"), ("awb", "Air waybill"), ("bl", "Bill of lading"), ("cmr", "CMR"), ("customs", "Customs document"), ("other", "Other")], default="other", max_length=20)),
                ("title", models.CharField(max_length=160)), ("file", models.FileField(upload_to="shipment_documents/%Y/%m/")), ("is_customer_visible", models.BooleanField(default=True)), ("uploaded_at", models.DateTimeField(auto_now_add=True)),
                ("shipment", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="documents", to="shipments.shipment")),
            ], options={"ordering": ["-uploaded_at"]},
        ),
        migrations.AddIndex(model_name="shipment", index=models.Index(fields=["status", "-created_at"], name="ship_status_created_idx")),
        migrations.AddIndex(model_name="shipment", index=models.Index(fields=["user", "-created_at"], name="ship_user_created_idx")),
        migrations.AddIndex(model_name="quoterequest", index=models.Index(fields=["status", "-created_at"], name="quote_status_created_idx")),
        migrations.AddIndex(model_name="quoterequest", index=models.Index(fields=["user", "-created_at"], name="quote_user_created_idx")),
        migrations.AddIndex(model_name="shipmentevent", index=models.Index(fields=["shipment", "-occurred_at"], name="event_ship_time_idx")),
    ]
