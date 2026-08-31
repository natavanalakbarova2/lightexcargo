import logging

from django.conf import settings
from django.contrib import messages
from django.core.mail import send_mail
from django.db.models import Q
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET

from .forms import ContactForm
from .models import Article, FAQ, Industry, NetworkLocation, Service, SiteSettings, TradeRoute
from .seo import base_seo, breadcrumb_schema
from .utils import client_ip, hash_ip, rate_limit, safe_jsonld

logger = logging.getLogger("lightexcargo")


def _service_schema(request, service):
    return {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": service.name,
        "description": service.short_description,
        "provider": {"@type": "Organization", "name": "Lightex Cargo", "url": settings.SITE_URL},
        "areaServed": "Worldwide",
        "url": request.build_absolute_uri(service.get_absolute_url()),
    }


def home(request):
    site = SiteSettings.load()
    services = Service.objects.filter(is_active=True, is_featured=True)[:6]
    routes = TradeRoute.objects.filter(is_active=True, is_featured=True)[:6]
    industries = Industry.objects.filter(is_active=True, is_featured=True)[:8]
    faqs = FAQ.objects.filter(is_active=True, is_featured=True)[:6]
    articles = Article.objects.filter(is_published=True, published_at__lte=timezone.now())[:3]
    schema = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "name": site.site_name,
        "url": settings.SITE_URL,
        "description": site.default_meta_description,
    }
    context = {
        "services": services,
        "routes": routes,
        "industries": industries,
        "faqs": faqs,
        "articles": articles,
        **base_seo(
            request,
            title=site.default_meta_title,
            description=site.default_meta_description,
            schema=schema,
        ),
    }
    return render(request, "core/home.html", context)


def services(request):
    items = Service.objects.filter(is_active=True)
    return render(request, "core/services.html", {
        "services": items,
        **base_seo(
            request,
            title="International Freight Services | Lightex Cargo",
            description="Explore Lightex Cargo air freight, ocean freight, road transport, rail freight, customs clearance and warehousing solutions.",
        ),
    })


def service_detail(request, slug):
    item = get_object_or_404(Service, slug=slug, is_active=True)
    title = item.seo_title or f"{item.name} Services | Lightex Cargo"
    description = item.seo_description or item.short_description
    return render(request, "core/service_detail.html", {
        "service": item,
        "breadcrumbs": [("Home", reverse("home")), ("Services", reverse("services")), (item.name, item.get_absolute_url())],
        **base_seo(request, title=title, description=description, canonical=item.canonical_override or None, noindex=not item.is_indexable, schema=_service_schema(request, item)),
    })


def routes(request):
    q = request.GET.get("q", "").strip()
    items = TradeRoute.objects.filter(is_active=True)
    if q:
        items = items.filter(Q(origin__icontains=q) | Q(destination__icontains=q) | Q(name__icontains=q))
    return render(request, "core/routes.html", {
        "routes": items,
        "query": q,
        **base_seo(
            request,
            title="Global Freight Routes & Trade Lanes | Lightex Cargo",
            description="Explore key Lightex Cargo international freight corridors across China, Europe, the Caucasus, Turkey and Central Asia.",
        ),
    })


def route_detail(request, slug):
    item = get_object_or_404(TradeRoute, slug=slug, is_active=True)
    modes = [
        {"name": "Air Freight", "key": "air", "time": item.air_transit or "Ask for schedule", "best": "Urgent, high-value and time-sensitive cargo"},
        {"name": "Rail Freight", "key": "rail", "time": item.rail_transit or "Ask for schedule", "best": "Balanced speed and cost on supported corridors"},
        {"name": "Road Freight", "key": "road", "time": item.road_transit or "Ask for schedule", "best": "Flexible door-to-door and regional transport"},
        {"name": "Ocean Freight", "key": "ocean", "time": item.ocean_transit or "Ask for schedule", "best": "Large volume, FCL and LCL economy"},
    ]
    schema = breadcrumb_schema(request, [("Home", reverse("home")), ("Routes", reverse("routes")), (item.name, item.get_absolute_url())])
    return render(request, "core/route_detail.html", {
        "route": item,
        "modes": modes,
        **base_seo(
            request,
            title=item.seo_title or f"{item.origin} to {item.destination} Freight | Lightex Cargo",
            description=item.seo_description or item.summary[:300],
            canonical=item.canonical_override or None,
            noindex=not item.is_indexable,
            schema=schema,
        ),
    })


def industries(request):
    items = Industry.objects.filter(is_active=True)
    return render(request, "core/industries.html", {
        "industries": items,
        **base_seo(
            request,
            title="Industry Logistics Solutions | Lightex Cargo",
            description="Specialized freight and logistics support for automotive, electronics, industrial equipment, retail, food, energy and other sectors.",
        ),
    })


def industry_detail(request, slug):
    item = get_object_or_404(Industry, slug=slug, is_active=True)
    schema = {
        "@context": "https://schema.org",
        "@type": "Service",
        "name": f"{item.name} Logistics",
        "description": item.short_description,
        "provider": {"@type": "Organization", "name": "Lightex Cargo", "url": settings.SITE_URL},
        "areaServed": "Worldwide",
        "url": request.build_absolute_uri(item.get_absolute_url()),
    }
    return render(request, "core/industry_detail.html", {
        "industry": item,
        **base_seo(
            request,
            title=item.seo_title or f"{item.name} Logistics Solutions | Lightex Cargo",
            description=item.seo_description or item.short_description,
            canonical=item.canonical_override or None,
            noindex=not item.is_indexable,
            schema=schema,
        ),
    })


def network(request):
    locations = NetworkLocation.objects.filter(is_active=True)
    return render(request, "core/network.html", {
        "locations": locations,
        **base_seo(
            request,
            title="Global Logistics Network | Lightex Cargo",
            description="See Lightex Cargo operating coverage and partner-network reach across the Caucasus, Europe, China, Turkey and Central Asia.",
        ),
    })


def resources(request):
    articles = Article.objects.filter(is_published=True, published_at__lte=timezone.now())
    category = request.GET.get("category", "").strip()
    if category:
        articles = articles.filter(category__iexact=category)
    categories = Article.objects.filter(is_published=True).values_list("category", flat=True).distinct().order_by("category")
    return render(request, "core/resources.html", {
        "articles": articles,
        "categories": categories,
        "selected_category": category,
        **base_seo(
            request,
            title="Freight & Logistics Resources | Lightex Cargo",
            description="Practical guides on international freight, Incoterms, customs documentation, container shipping, air cargo and multimodal transport.",
        ),
    })


def article_detail(request, slug):
    article = get_object_or_404(Article, slug=slug, is_published=True, published_at__lte=timezone.now())
    schema = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": article.title,
        "description": article.excerpt,
        "datePublished": article.published_at.isoformat() if article.published_at else None,
        "dateModified": article.updated_at.isoformat(),
        "author": {"@type": "Organization", "name": "Lightex Cargo"},
        "publisher": {"@type": "Organization", "name": "Lightex Cargo"},
        "mainEntityOfPage": request.build_absolute_uri(article.get_absolute_url()),
    }
    return render(request, "core/article_detail.html", {
        "article": article,
        **base_seo(
            request,
            title=article.seo_title or f"{article.title} | Lightex Cargo",
            description=article.seo_description or article.excerpt,
            canonical=article.canonical_override or None,
            noindex=not article.is_indexable,
            schema=schema,
        ),
    })


def faq(request):
    items = FAQ.objects.filter(is_active=True)
    grouped = {}
    for item in items:
        grouped.setdefault(item.category, []).append(item)
    schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": item.question, "acceptedAnswer": {"@type": "Answer", "text": item.answer}}
            for item in items[:20]
        ],
    }
    return render(request, "core/faq.html", {
        "faq_groups": grouped,
        **base_seo(
            request,
            title="International Freight FAQ | Lightex Cargo",
            description="Answers to common questions about freight quotes, tracking, air cargo, ocean freight, customs documents, Incoterms and transit planning.",
            schema=schema,
        ),
    })


def about(request):
    return render(request, "core/about.html", {
        **base_seo(
            request,
            title="About Lightex Cargo | International Freight Forwarding",
            description="Learn about Lightex Cargo's approach to international freight forwarding, transparent communication and multimodal logistics coordination.",
        )
    })


def contact(request):
    if request.method == "POST":
        if not rate_limit(request, "contact", 5, 3600):
            messages.error(request, "Too many requests were sent from this connection. Please try again later or email us directly.")
            return redirect("contact")
        form = ContactForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.source_page = request.POST.get("source_page", request.META.get("HTTP_REFERER", ""))[:220]
            obj.user_agent = request.META.get("HTTP_USER_AGENT", "")[:300]
            obj.ip_hash = hash_ip(client_ip(request))
            obj.save()
            try:
                send_mail(
                    subject=f"[Lightex Website] {obj.subject}",
                    message=f"From: {obj.name} <{obj.email}>\nCompany: {obj.company}\nPhone: {obj.phone}\n\n{obj.message}",
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[SiteSettings.load().contact_email],
                    fail_silently=True,
                )
            except Exception:
                logger.exception("Contact notification email failed")
            messages.success(request, "Thank you. Your message has been received by the Lightex team.")
            return redirect("contact")
    else:
        form = ContactForm()
    return render(request, "core/contact.html", {
        "form": form,
        **base_seo(
            request,
            title="Contact Lightex Cargo | Freight & Logistics Support",
            description="Contact Lightex Cargo for international freight quotations, shipment support, customs coordination and logistics enquiries.",
        ),
    })


def privacy(request):
    return render(request, "core/privacy.html", {
        **base_seo(request, title="Privacy Policy | Lightex Cargo", description="Lightex Cargo website privacy information and data handling principles.", noindex=False)
    })


def terms(request):
    return render(request, "core/terms.html", {
        **base_seo(request, title="Website Terms | Lightex Cargo", description="Terms for using the Lightex Cargo website and digital services.", noindex=False)
    })


@require_GET
def robots_txt(request):
    sitemap_url = f"{settings.SITE_URL}/sitemap.xml"
    body = "\n".join([
        "User-agent: *",
        "Allow: /",
        "Disallow: /admin/",
        "Disallow: /control/",
        "Disallow: /accounts/",
        "Disallow: /*?*tracking_number=",
        f"Sitemap: {sitemap_url}",
        "",
    ])
    return HttpResponse(body, content_type="text/plain; charset=utf-8")


def custom_404(request, exception=None):
    context = base_seo(request, title="Page not found | Lightex Cargo", description="The requested page could not be found.", noindex=True)
    return render(request, "404.html", context, status=404)


def custom_500(request):
    context = {"meta_title": "Temporary error | Lightex Cargo", "meta_description": "A temporary error occurred.", "meta_robots": "noindex,nofollow"}
    return render(request, "500.html", context, status=500)
