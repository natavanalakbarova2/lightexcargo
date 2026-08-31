from django.db import migrations, models


class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="SiteSettings",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)), ("updated_at", models.DateTimeField(auto_now=True)),
                ("site_name", models.CharField(default="Lightex Cargo", max_length=120)), ("legal_name", models.CharField(default="Lightex Cargo", max_length=180)),
                ("tagline", models.CharField(default="Global Logistics. Delivered Without Limits.", max_length=220)),
                ("default_meta_title", models.CharField(default="Lightex Cargo | Global Freight Forwarding", max_length=160)),
                ("default_meta_description", models.CharField(default="International air, ocean, road, rail and multimodal freight forwarding with shipment tracking and responsive logistics support.", max_length=320)),
                ("contact_email", models.EmailField(default="info@lightexcargo.com", max_length=254)), ("sales_email", models.EmailField(default="sales@lightexcargo.com", max_length=254)), ("support_email", models.EmailField(default="support@lightexcargo.com", max_length=254)),
                ("phone", models.CharField(blank=True, max_length=50)), ("whatsapp", models.CharField(blank=True, max_length=50)),
                ("address_line", models.CharField(blank=True, default="Baku, Azerbaijan", max_length=220)), ("city", models.CharField(blank=True, default="Baku", max_length=100)), ("country", models.CharField(blank=True, default="Azerbaijan", max_length=100)),
                ("linkedin_url", models.URLField(blank=True)), ("instagram_url", models.URLField(blank=True)), ("facebook_url", models.URLField(blank=True)),
                ("analytics_id", models.CharField(blank=True, max_length=80)), ("search_console_verification", models.CharField(blank=True, max_length=180)),
                ("quote_response_text", models.CharField(default="Our team reviews most quote requests within one business day.", max_length=240)), ("is_maintenance_mode", models.BooleanField(default=False)),
            ], options={"verbose_name_plural": "Site settings"},
        ),
        migrations.CreateModel(
            name="Service",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("created_at", models.DateTimeField(auto_now_add=True)), ("updated_at", models.DateTimeField(auto_now=True)),
                ("seo_title", models.CharField(blank=True, max_length=160)), ("seo_description", models.CharField(blank=True, max_length=320)), ("og_title", models.CharField(blank=True, max_length=160)), ("og_description", models.CharField(blank=True, max_length=320)), ("canonical_override", models.URLField(blank=True)), ("is_indexable", models.BooleanField(default=True)),
                ("name", models.CharField(max_length=120)), ("slug", models.SlugField(unique=True)), ("eyebrow", models.CharField(default="FREIGHT SERVICE", max_length=80)), ("short_description", models.CharField(max_length=240)), ("description", models.TextField(blank=True)), ("icon", models.CharField(blank=True, max_length=12)),
                ("features", models.JSONField(blank=True, default=list)), ("use_cases", models.JSONField(blank=True, default=list)), ("process_steps", models.JSONField(blank=True, default=list)),
                ("sort_order", models.PositiveIntegerField(default=0)), ("is_featured", models.BooleanField(default=True)), ("is_active", models.BooleanField(default=True)),
            ], options={"ordering": ["sort_order", "name"]},
        ),
        migrations.CreateModel(
            name="TradeRoute",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("created_at", models.DateTimeField(auto_now_add=True)), ("updated_at", models.DateTimeField(auto_now=True)),
                ("seo_title", models.CharField(blank=True, max_length=160)), ("seo_description", models.CharField(blank=True, max_length=320)), ("og_title", models.CharField(blank=True, max_length=160)), ("og_description", models.CharField(blank=True, max_length=320)), ("canonical_override", models.URLField(blank=True)), ("is_indexable", models.BooleanField(default=True)),
                ("name", models.CharField(max_length=180)), ("slug", models.SlugField(unique=True)), ("origin", models.CharField(max_length=120)), ("origin_country", models.CharField(blank=True, max_length=100)), ("destination", models.CharField(max_length=120)), ("destination_country", models.CharField(blank=True, max_length=100)), ("summary", models.TextField(blank=True)), ("highlights", models.JSONField(blank=True, default=list)),
                ("air_transit", models.CharField(blank=True, max_length=80)), ("rail_transit", models.CharField(blank=True, max_length=80)), ("road_transit", models.CharField(blank=True, max_length=80)), ("ocean_transit", models.CharField(blank=True, max_length=80)),
                ("is_featured", models.BooleanField(default=False)), ("is_active", models.BooleanField(default=True)), ("sort_order", models.PositiveIntegerField(default=0)),
            ], options={"ordering": ["sort_order", "name"]},
        ),
        migrations.CreateModel(
            name="Industry",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("created_at", models.DateTimeField(auto_now_add=True)), ("updated_at", models.DateTimeField(auto_now=True)),
                ("seo_title", models.CharField(blank=True, max_length=160)), ("seo_description", models.CharField(blank=True, max_length=320)), ("og_title", models.CharField(blank=True, max_length=160)), ("og_description", models.CharField(blank=True, max_length=320)), ("canonical_override", models.URLField(blank=True)), ("is_indexable", models.BooleanField(default=True)),
                ("name", models.CharField(max_length=140)), ("slug", models.SlugField(unique=True)), ("icon", models.CharField(blank=True, max_length=12)), ("short_description", models.CharField(max_length=240)), ("description", models.TextField(blank=True)), ("capabilities", models.JSONField(blank=True, default=list)), ("compliance_notes", models.JSONField(blank=True, default=list)),
                ("sort_order", models.PositiveIntegerField(default=0)), ("is_featured", models.BooleanField(default=True)), ("is_active", models.BooleanField(default=True)),
            ], options={"ordering": ["sort_order", "name"], "verbose_name_plural": "Industries"},
        ),
        migrations.CreateModel(
            name="NetworkLocation",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("created_at", models.DateTimeField(auto_now_add=True)), ("updated_at", models.DateTimeField(auto_now=True)),
                ("city", models.CharField(max_length=100)), ("country", models.CharField(max_length=100)), ("region", models.CharField(blank=True, max_length=100)),
                ("kind", models.CharField(choices=[("office", "Lightex office"), ("operations", "Lightex operations"), ("partner", "Partner network"), ("coverage", "Service coverage")], default="coverage", max_length=20)),
                ("address", models.CharField(blank=True, max_length=220)), ("email", models.EmailField(blank=True, max_length=254)), ("phone", models.CharField(blank=True, max_length=50)), ("notes", models.CharField(blank=True, max_length=240)),
                ("latitude", models.DecimalField(blank=True, decimal_places=6, max_digits=9, null=True)), ("longitude", models.DecimalField(blank=True, decimal_places=6, max_digits=9, null=True)),
                ("sort_order", models.PositiveIntegerField(default=0)), ("is_active", models.BooleanField(default=True)),
            ], options={"ordering": ["sort_order", "country", "city"]},
        ),
        migrations.CreateModel(
            name="FAQ",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("created_at", models.DateTimeField(auto_now_add=True)), ("updated_at", models.DateTimeField(auto_now=True)),
                ("category", models.CharField(default="General", max_length=80)), ("question", models.CharField(max_length=240)), ("answer", models.TextField()), ("sort_order", models.PositiveIntegerField(default=0)), ("is_featured", models.BooleanField(default=False)), ("is_active", models.BooleanField(default=True)),
            ], options={"ordering": ["sort_order", "question"], "verbose_name": "FAQ", "verbose_name_plural": "FAQs"},
        ),
        migrations.CreateModel(
            name="Article",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("created_at", models.DateTimeField(auto_now_add=True)), ("updated_at", models.DateTimeField(auto_now=True)),
                ("seo_title", models.CharField(blank=True, max_length=160)), ("seo_description", models.CharField(blank=True, max_length=320)), ("og_title", models.CharField(blank=True, max_length=160)), ("og_description", models.CharField(blank=True, max_length=320)), ("canonical_override", models.URLField(blank=True)), ("is_indexable", models.BooleanField(default=True)),
                ("title", models.CharField(max_length=180)), ("slug", models.SlugField(unique=True)), ("excerpt", models.CharField(max_length=320)), ("body", models.TextField()), ("category", models.CharField(default="Logistics Guide", max_length=100)), ("reading_minutes", models.PositiveSmallIntegerField(default=5)), ("published_at", models.DateTimeField(blank=True, null=True)), ("is_published", models.BooleanField(default=True)), ("is_featured", models.BooleanField(default=False)),
            ], options={"ordering": ["-published_at", "-created_at"]},
        ),
        migrations.CreateModel(
            name="ContactMessage",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("created_at", models.DateTimeField(auto_now_add=True)), ("updated_at", models.DateTimeField(auto_now=True)),
                ("name", models.CharField(max_length=120)), ("email", models.EmailField(max_length=254)), ("phone", models.CharField(blank=True, max_length=50)), ("company", models.CharField(blank=True, max_length=160)), ("subject", models.CharField(max_length=180)), ("message", models.TextField()),
                ("status", models.CharField(choices=[("new", "New"), ("in_progress", "In progress"), ("closed", "Closed")], default="new", max_length=20)), ("priority", models.CharField(choices=[("normal", "Normal"), ("high", "High"), ("urgent", "Urgent")], default="normal", max_length=16)),
                ("source_page", models.CharField(blank=True, max_length=220)), ("user_agent", models.CharField(blank=True, max_length=300)), ("ip_hash", models.CharField(blank=True, max_length=64)), ("consent", models.BooleanField(default=False)), ("internal_notes", models.TextField(blank=True)),
            ], options={"ordering": ["-created_at"]},
        ),
        migrations.AddIndex(model_name="contactmessage", index=models.Index(fields=["status", "-created_at"], name="core_contact_status_created_idx")),
    ]
