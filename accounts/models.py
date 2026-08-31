from django.contrib.auth.models import User
from django.db import models


class CustomerProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="customer_profile")
    company = models.CharField(max_length=160, blank=True)
    phone = models.CharField(max_length=50, blank=True)
    job_title = models.CharField(max_length=120, blank=True)
    country = models.CharField(max_length=100, blank=True)
    preferred_language = models.CharField(
        max_length=5,
        choices=[("en", "English"), ("az", "Azərbaycan dili"), ("ru", "Русский")],
        default="en",
    )
    email_shipment_updates = models.BooleanField(default=True)
    email_quote_updates = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.user.email or self.user.username
