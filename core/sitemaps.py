from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from django.utils import timezone

from .models import Article, Industry, Service, TradeRoute


class BaseI18nSitemap(Sitemap):
    protocol = "https"
    i18n = True
    alternates = True
    x_default = True


class StaticSitemap(BaseI18nSitemap):
    priority = 0.7
    changefreq = "weekly"

    def items(self):
        return ["home", "services", "routes", "industries", "network", "resources", "faq", "about", "contact"]

    def location(self, item):
        return reverse(item)

    def priority(self, item):
        return 1.0 if item == "home" else 0.8 if item in {"services", "routes", "industries"} else 0.6


class ServiceSitemap(BaseI18nSitemap):
    changefreq = "monthly"
    priority = 0.9

    def items(self):
        return Service.objects.filter(is_active=True, is_indexable=True)

    def lastmod(self, obj):
        return obj.updated_at


class RouteSitemap(BaseI18nSitemap):
    changefreq = "weekly"
    priority = 0.85

    def items(self):
        return TradeRoute.objects.filter(is_active=True, is_indexable=True)

    def lastmod(self, obj):
        return obj.updated_at


class IndustrySitemap(BaseI18nSitemap):
    changefreq = "monthly"
    priority = 0.8

    def items(self):
        return Industry.objects.filter(is_active=True, is_indexable=True)

    def lastmod(self, obj):
        return obj.updated_at


class ArticleSitemap(BaseI18nSitemap):
    changefreq = "monthly"
    priority = 0.65

    def items(self):
        return Article.objects.filter(is_published=True, is_indexable=True, published_at__lte=timezone.now())

    def lastmod(self, obj):
        return obj.updated_at


SITEMAPS = {
    "static": StaticSitemap,
    "services": ServiceSitemap,
    "routes": RouteSitemap,
    "industries": IndustrySitemap,
    "resources": ArticleSitemap,
}
