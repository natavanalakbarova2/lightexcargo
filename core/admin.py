from django.contrib import admin
from .models import Article, ContactMessage, FAQ, Industry, NetworkLocation, Service, SiteSettings, TradeRoute

admin.site.site_header = "Lightex Cargo Control Center"
admin.site.site_title = "Lightex Cargo Admin"
admin.site.index_title = "Operations & Website Management"


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Brand", {"fields": ("site_name", "legal_name", "tagline")}),
        ("SEO defaults", {"fields": ("default_meta_title", "default_meta_description", "search_console_verification", "analytics_id")}),
        ("Contact", {"fields": ("contact_email", "sales_email", "support_email", "phone", "whatsapp", "address_line", "city", "country")}),
        ("Social", {"fields": ("linkedin_url", "instagram_url", "facebook_url")}),
        ("Operations", {"fields": ("quote_response_text", "is_maintenance_mode")}),
    )

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "sort_order", "is_featured", "is_active", "is_indexable", "updated_at")
    list_editable = ("sort_order", "is_featured", "is_active", "is_indexable")
    list_filter = ("is_featured", "is_active", "is_indexable")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "short_description", "description")
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ("Content", {"fields": ("name", "slug", "eyebrow", "icon", "short_description", "description", "features", "use_cases", "process_steps")}),
        ("Display", {"fields": ("sort_order", "is_featured", "is_active")}),
        ("SEO", {"fields": ("seo_title", "seo_description", "og_title", "og_description", "canonical_override", "is_indexable")}),
        ("System", {"fields": ("created_at", "updated_at")}),
    )


@admin.register(TradeRoute)
class TradeRouteAdmin(admin.ModelAdmin):
    list_display = ("name", "origin", "destination", "is_featured", "is_active", "is_indexable", "updated_at")
    list_filter = ("is_featured", "is_active", "is_indexable", "origin_country", "destination_country")
    list_editable = ("is_featured", "is_active", "is_indexable")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "origin", "destination", "summary")
    readonly_fields = ("created_at", "updated_at")
    fieldsets = (
        ("Route", {"fields": ("name", "slug", "origin", "origin_country", "destination", "destination_country", "summary", "highlights")}),
        ("Planning transit ranges", {"fields": ("air_transit", "rail_transit", "road_transit", "ocean_transit"), "description": "Use indicative ranges only and keep them current."}),
        ("Display", {"fields": ("sort_order", "is_featured", "is_active")}),
        ("SEO", {"fields": ("seo_title", "seo_description", "og_title", "og_description", "canonical_override", "is_indexable")}),
        ("System", {"fields": ("created_at", "updated_at")}),
    )


@admin.register(Industry)
class IndustryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "sort_order", "is_featured", "is_active", "is_indexable")
    list_editable = ("sort_order", "is_featured", "is_active", "is_indexable")
    list_filter = ("is_featured", "is_active", "is_indexable")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "short_description", "description")
    readonly_fields = ("created_at", "updated_at")


@admin.register(NetworkLocation)
class NetworkLocationAdmin(admin.ModelAdmin):
    list_display = ("city", "country", "kind", "sort_order", "is_active")
    list_editable = ("sort_order", "is_active")
    list_filter = ("kind", "country", "is_active")
    search_fields = ("city", "country", "address", "notes")


@admin.register(FAQ)
class FAQAdmin(admin.ModelAdmin):
    list_display = ("question", "category", "sort_order", "is_featured", "is_active", "updated_at")
    list_editable = ("sort_order", "is_featured", "is_active")
    list_filter = ("category", "is_featured", "is_active")
    search_fields = ("question", "answer")


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "published_at", "is_featured", "is_published", "is_indexable", "updated_at")
    list_editable = ("is_featured", "is_published", "is_indexable")
    list_filter = ("category", "is_featured", "is_published", "is_indexable")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "excerpt", "body")
    date_hierarchy = "published_at"
    readonly_fields = ("created_at", "updated_at")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "company", "subject", "priority", "status", "created_at")
    list_filter = ("status", "priority", "created_at")
    list_editable = ("priority", "status")
    search_fields = ("name", "email", "company", "subject", "message", "internal_notes")
    readonly_fields = ("source_page", "user_agent", "ip_hash", "created_at", "updated_at")
    date_hierarchy = "created_at"
