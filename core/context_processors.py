from datetime import datetime

from django.conf import settings
from django.db.utils import OperationalError, ProgrammingError

from .models import Service, SiteSettings
from .seo import organization_schema
from .utils import safe_jsonld


def global_context(request):
    try:
        site = SiteSettings.load()
        nav_services = list(Service.objects.filter(is_active=True).order_by("sort_order", "name")[:6])
    except (OperationalError, ProgrammingError):
        site = SiteSettings()
        nav_services = []

    return {
        "SITE_URL": settings.SITE_URL,
        "SITE_SETTINGS": site,
        "CONTACT_EMAIL": site.contact_email or settings.CONTACT_EMAIL,
        "SALES_EMAIL": site.sales_email or settings.SALES_EMAIL,
        "SUPPORT_EMAIL": site.support_email or settings.SUPPORT_EMAIL,
        "NAV_SERVICES": nav_services,
        "CURRENT_YEAR": datetime.now().year,
        "organization_schema_json": safe_jsonld(organization_schema(site, settings.SITE_URL)),
    }
