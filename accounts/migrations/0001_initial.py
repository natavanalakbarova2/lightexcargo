from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(
            name="CustomerProfile",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("company", models.CharField(blank=True, max_length=160)), ("phone", models.CharField(blank=True, max_length=50)), ("job_title", models.CharField(blank=True, max_length=120)), ("country", models.CharField(blank=True, max_length=100)),
                ("preferred_language", models.CharField(choices=[("en", "English"), ("az", "Azərbaycan dili"), ("ru", "Русский")], default="en", max_length=5)),
                ("email_shipment_updates", models.BooleanField(default=True)), ("email_quote_updates", models.BooleanField(default=True)), ("created_at", models.DateTimeField(auto_now_add=True)), ("updated_at", models.DateTimeField(auto_now=True)),
                ("user", models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name="customer_profile", to=settings.AUTH_USER_MODEL)),
            ],
        )
    ]
