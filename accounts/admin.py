from django.contrib import admin
from .models import CustomerProfile


@admin.register(CustomerProfile)
class CustomerProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "company", "phone", "country", "preferred_language", "updated_at")
    list_filter = ("preferred_language", "email_shipment_updates", "email_quote_updates")
    search_fields = ("user__email", "user__first_name", "user__last_name", "company", "phone")
    autocomplete_fields = ("user",)
