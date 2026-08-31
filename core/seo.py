from django.conf import settings
from django.urls import translate_url

from .utils import safe_jsonld


def base_seo(request, *, title, description, canonical=None, noindex=False, image=None, schema=None):
    canonical_url = canonical or f"{settings.SITE_URL}{request.path}"
    language_links = []
    for code, label in settings.LANGUAGES:
        language_links.append({"code": code, "label": label, "url": translate_url(canonical_url, code)})
    return {
        "meta_title": title,
        "meta_description": description,
        "canonical_url": canonical_url,
        "meta_robots": "noindex,nofollow" if noindex else "index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1",
        "og_image": image,
        "language_links": language_links,
        "x_default_url": next((x["url"] for x in language_links if x["code"] == settings.LANGUAGE_CODE), canonical_url),
        "page_schema_json": safe_jsonld(schema) if schema else "",
    }


def breadcrumb_schema(request, crumbs):
    items = []
    for position, (name, path) in enumerate(crumbs, start=1):
        items.append({
            "@type": "ListItem",
            "position": position,
            "name": name,
            "item": request.build_absolute_uri(path),
        })
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


def organization_schema(site, site_url):
    same_as = [u for u in [site.linkedin_url, site.instagram_url, site.facebook_url] if u]
    data = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "name": site.legal_name,
        "url": site_url,
        "email": site.contact_email,
        "description": site.default_meta_description,
        "address": {
            "@type": "PostalAddress",
            "addressLocality": site.city,
            "addressCountry": site.country,
            "streetAddress": site.address_line,
        },
    }
    if site.phone:
        data["telephone"] = site.phone
    if same_as:
        data["sameAs"] = same_as
    return data
