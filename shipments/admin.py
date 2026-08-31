from django.contrib import admin
from .models import QuoteRequest, Shipment, ShipmentDocument, ShipmentEvent


class ShipmentEventInline(admin.TabularInline):
    model = ShipmentEvent
    extra = 0
    ordering = ("-occurred_at",)
    fields = ("event_type", "status", "location", "description", "occurred_at", "is_customer_visible")


class ShipmentDocumentInline(admin.TabularInline):
    model = ShipmentDocument
    extra = 0
    fields = ("document_type", "title", "file", "is_customer_visible")


@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = ("tracking_number", "mode", "origin", "destination", "status", "current_location", "eta", "user", "updated_at")
    list_filter = ("mode", "status", "is_public_tracking_enabled", "created_at")
    search_fields = ("tracking_number", "external_reference", "customer_reference", "origin", "destination", "carrier", "user__email")
    list_editable = ("status",)
    autocomplete_fields = ("user",)
    readonly_fields = ("created_at", "updated_at")
    date_hierarchy = "created_at"
    inlines = [ShipmentEventInline, ShipmentDocumentInline]
    fieldsets = (
        ("Customer & references", {"fields": ("user", "tracking_number", "external_reference", "customer_reference", "is_public_tracking_enabled")}),
        ("Route", {"fields": ("mode", "origin", "destination", "status", "current_location", "incoterm")}),
        ("Transport", {"fields": ("carrier", "vessel_flight_train", "departure_at", "eta", "delivered_at")}),
        ("Cargo", {"fields": ("pieces", "weight_kg", "volume_m3", "cargo_description")}),
        ("Internal", {"fields": ("notes", "created_at", "updated_at")}),
    )


@admin.register(ShipmentEvent)
class ShipmentEventAdmin(admin.ModelAdmin):
    list_display = ("shipment", "event_type", "status", "location", "occurred_at", "is_customer_visible")
    search_fields = ("shipment__tracking_number", "status", "location")
    list_filter = ("event_type", "is_customer_visible", "occurred_at")
    autocomplete_fields = ("shipment",)


@admin.register(ShipmentDocument)
class ShipmentDocumentAdmin(admin.ModelAdmin):
    list_display = ("shipment", "document_type", "title", "is_customer_visible", "uploaded_at")
    list_filter = ("document_type", "is_customer_visible")
    search_fields = ("shipment__tracking_number", "title")
    autocomplete_fields = ("shipment",)


@admin.register(QuoteRequest)
class QuoteRequestAdmin(admin.ModelAdmin):
    list_display = ("reference", "origin", "destination", "mode", "full_name", "company", "status", "quoted_price", "quoted_currency", "created_at")
    list_filter = ("status", "mode", "load_type", "is_dangerous_goods", "is_temperature_controlled", "created_at")
    list_editable = ("status",)
    search_fields = ("reference", "full_name", "email", "phone", "company", "origin", "destination", "hs_code")
    readonly_fields = ("reference", "public_id", "source_page", "created_at", "updated_at")
    date_hierarchy = "created_at"
    fieldsets = (
        ("Customer", {"fields": ("user", "full_name", "email", "phone", "company", "consent")}),
        ("Route", {"fields": ("reference", "public_id", "origin", "destination", "pickup_address", "delivery_address", "mode", "incoterm", "ready_date")}),
        ("Cargo", {"fields": ("load_type", "cargo_type", "hs_code", "pieces", "weight_kg", "volume_m3", "length_cm", "width_cm", "height_cm", "is_dangerous_goods", "is_temperature_controlled", "details")}),
        ("Commercial", {"fields": ("status", "quoted_price", "quoted_currency", "quote_valid_until", "public_notes", "internal_notes")}),
        ("System", {"fields": ("source_page", "created_at", "updated_at")}),
    )
