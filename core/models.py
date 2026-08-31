from django.db import models
from django.urls import reverse


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SiteSettings(TimeStampedModel):
    site_name = models.CharField(max_length=120, default="Lightex Cargo")
    legal_name = models.CharField(max_length=180, default="Lightex Cargo")
    tagline = models.CharField(max_length=220, default="Global Logistics. Delivered Without Limits.")
    default_meta_title = models.CharField(max_length=160, default="Lightex Cargo | Global Freight Forwarding")
    default_meta_description = models.CharField(
        max_length=320,
        default="International air, ocean, road, rail and multimodal freight forwarding with shipment tracking and responsive logistics support.",
    )
    contact_email = models.EmailField(default="info@lightexcargo.com")
    sales_email = models.EmailField(default="sales@lightexcargo.com")
    support_email = models.EmailField(default="support@lightexcargo.com")
    phone = models.CharField(max_length=50, blank=True)
    whatsapp = models.CharField(max_length=50, blank=True)
    address_line = models.CharField(max_length=220, blank=True, default="Baku, Azerbaijan")
    city = models.CharField(max_length=100, blank=True, default="Baku")
    country = models.CharField(max_length=100, blank=True, default="Azerbaijan")
    linkedin_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    facebook_url = models.URLField(blank=True)
    analytics_id = models.CharField(max_length=80, blank=True)
    search_console_verification = models.CharField(max_length=180, blank=True)
    quote_response_text = models.CharField(max_length=240, default="Our team reviews most quote requests within one business day.")
    is_maintenance_mode = models.BooleanField(default=False)

    class Meta:
        verbose_name_plural = "Site settings"

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    def __str__(self):
        return self.site_name


class SEOContentMixin(models.Model):
    seo_title = models.CharField(max_length=160, blank=True)
    seo_description = models.CharField(max_length=320, blank=True)
    og_title = models.CharField(max_length=160, blank=True)
    og_description = models.CharField(max_length=320, blank=True)
    canonical_override = models.URLField(blank=True)
    is_indexable = models.BooleanField(default=True)

    class Meta:
        abstract = True


class Service(TimeStampedModel, SEOContentMixin):
    name = models.CharField(max_length=120)
    slug = models.SlugField(unique=True)
    eyebrow = models.CharField(max_length=80, default="FREIGHT SERVICE")
    short_description = models.CharField(max_length=240)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=12, blank=True)
    features = models.JSONField(default=list, blank=True)
    use_cases = models.JSONField(default=list, blank=True)
    process_steps = models.JSONField(default=list, blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "name"]

    def get_absolute_url(self):
        return reverse("service_detail", kwargs={"slug": self.slug})

    def __str__(self):
        return self.name


class TradeRoute(TimeStampedModel, SEOContentMixin):
    name = models.CharField(max_length=180)
    slug = models.SlugField(unique=True)
    origin = models.CharField(max_length=120)
    origin_country = models.CharField(max_length=100, blank=True)
    destination = models.CharField(max_length=120)
    destination_country = models.CharField(max_length=100, blank=True)
    summary = models.TextField(blank=True)
    highlights = models.JSONField(default=list, blank=True)
    air_transit = models.CharField(max_length=80, blank=True)
    rail_transit = models.CharField(max_length=80, blank=True)
    road_transit = models.CharField(max_length=80, blank=True)
    ocean_transit = models.CharField(max_length=80, blank=True)
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name"]

    def get_absolute_url(self):
        return reverse("route_detail", kwargs={"slug": self.slug})

    def __str__(self):
        return self.name


class Industry(TimeStampedModel, SEOContentMixin):
    name = models.CharField(max_length=140)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=12, blank=True)
    short_description = models.CharField(max_length=240)
    description = models.TextField(blank=True)
    capabilities = models.JSONField(default=list, blank=True)
    compliance_notes = models.JSONField(default=list, blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name_plural = "Industries"

    def get_absolute_url(self):
        return reverse("industry_detail", kwargs={"slug": self.slug})

    def __str__(self):
        return self.name


class NetworkLocation(TimeStampedModel):
    KIND_CHOICES = [
        ("office", "Lightex office"),
        ("operations", "Lightex operations"),
        ("partner", "Partner network"),
        ("coverage", "Service coverage"),
    ]
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100)
    region = models.CharField(max_length=100, blank=True)
    kind = models.CharField(max_length=20, choices=KIND_CHOICES, default="coverage")
    address = models.CharField(max_length=220, blank=True)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=50, blank=True)
    notes = models.CharField(max_length=240, blank=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    sort_order = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "country", "city"]

    def __str__(self):
        return f"{self.city}, {self.country}"


class FAQ(TimeStampedModel):
    category = models.CharField(max_length=80, default="General")
    question = models.CharField(max_length=240)
    answer = models.TextField()
    sort_order = models.PositiveIntegerField(default=0)
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "question"]
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"

    def __str__(self):
        return self.question


class Article(TimeStampedModel, SEOContentMixin):
    title = models.CharField(max_length=180)
    slug = models.SlugField(unique=True)
    excerpt = models.CharField(max_length=320)
    body = models.TextField()
    category = models.CharField(max_length=100, default="Logistics Guide")
    reading_minutes = models.PositiveSmallIntegerField(default=5)
    published_at = models.DateTimeField(null=True, blank=True)
    is_published = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)

    class Meta:
        ordering = ["-published_at", "-created_at"]

    def get_absolute_url(self):
        return reverse("article_detail", kwargs={"slug": self.slug})

    def __str__(self):
        return self.title


class ContactMessage(TimeStampedModel):
    STATUS_CHOICES = [("new", "New"), ("in_progress", "In progress"), ("closed", "Closed")]
    PRIORITY_CHOICES = [("normal", "Normal"), ("high", "High"), ("urgent", "Urgent")]
    name = models.CharField(max_length=120)
    email = models.EmailField()
    phone = models.CharField(max_length=50, blank=True)
    company = models.CharField(max_length=160, blank=True)
    subject = models.CharField(max_length=180)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="new")
    priority = models.CharField(max_length=16, choices=PRIORITY_CHOICES, default="normal")
    source_page = models.CharField(max_length=220, blank=True)
    user_agent = models.CharField(max_length=300, blank=True)
    ip_hash = models.CharField(max_length=64, blank=True)
    consent = models.BooleanField(default=False)
    internal_notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [models.Index(fields=["status", "-created_at"])]

    def __str__(self):
        return f"{self.name}: {self.subject}"
