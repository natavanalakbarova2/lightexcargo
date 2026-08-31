import json
import logging

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.db.models import Prefetch, Q
from django.http import FileResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_GET, require_POST

from core.models import SiteSettings
from core.seo import base_seo
from core.utils import rate_limit
from .forms import QuoteForm, TrackingForm
from .models import QuoteRequest, Shipment, ShipmentDocument, ShipmentEvent

logger = logging.getLogger("lightexcargo")


def _public_shipment_queryset():
    visible_events = ShipmentEvent.objects.filter(is_customer_visible=True).order_by("-occurred_at")
    return Shipment.objects.filter(is_public_tracking_enabled=True).prefetch_related(Prefetch("events", queryset=visible_events))


def _find_public_shipment(value):
    qs = _public_shipment_queryset()
    return qs.filter(Q(tracking_number__iexact=value) | Q(external_reference__iexact=value)).first()


def tracking(request):
    shipment = None
    searched = False
    blocked = False
    form = TrackingForm(request.GET or None)
    if request.GET and form.is_valid():
        searched = True
        if not rate_limit(request, "tracking", 60, 3600):
            blocked = True
        else:
            shipment = _find_public_shipment(form.cleaned_data["tracking_number"])
    response = render(request, "shipments/tracking.html", {
        "form": form,
        "shipment": shipment,
        "searched": searched,
        "blocked": blocked,
        **base_seo(
            request,
            title="Track Shipment | Lightex Cargo",
            description="Track a Lightex Cargo shipment using your Lightex reference, AWB, bill of lading or registered external reference.",
            noindex=True,
        ),
    })
    if searched:
        response["Cache-Control"] = "no-store, private"
    return response


def quote(request):
    initial = {}
    for field in ["origin", "destination", "mode", "cargo_type", "weight_kg", "volume_m3"]:
        if request.GET.get(field):
            initial[field] = request.GET.get(field)
    if request.user.is_authenticated:
        initial.update({"full_name": request.user.get_full_name(), "email": request.user.email})
        profile = getattr(request.user, "customer_profile", None)
        if profile:
            initial.update({"phone": profile.phone, "company": profile.company})

    if request.method == "POST":
        if not rate_limit(request, "quote", 10, 3600):
            form = QuoteForm(request.POST)
            form.add_error(None, "Too many quote requests were sent from this connection. Please try again later or contact sales directly.")
        else:
            form = QuoteForm(request.POST)
            if form.is_valid():
                obj = form.save(commit=False)
                if request.user.is_authenticated:
                    obj.user = request.user
                obj.source_page = request.POST.get("source_page", request.META.get("HTTP_REFERER", ""))[:220]
                obj.save()
                try:
                    send_mail(
                        subject=f"[New quote] {obj.reference}: {obj.origin} → {obj.destination}",
                        message=(
                            f"Customer: {obj.full_name}\nCompany: {obj.company}\nEmail: {obj.email}\nPhone: {obj.phone}\n"
                            f"Mode: {obj.get_mode_display()}\nCargo: {obj.cargo_type}\nWeight: {obj.weight_kg} kg\n"
                            f"Volume: {obj.volume_m3} m³\n\n{obj.details}"
                        ),
                        from_email=settings.DEFAULT_FROM_EMAIL,
                        recipient_list=[SiteSettings.load().sales_email],
                        fail_silently=True,
                    )
                except Exception:
                    logger.exception("Quote notification email failed")
                return redirect("quote_success", public_id=obj.public_id)
    else:
        form = QuoteForm(initial=initial)

    return render(request, "shipments/quote.html", {
        "form": form,
        **base_seo(
            request,
            title="Get an International Freight Quote | Lightex Cargo",
            description="Request a freight quotation for air, ocean, road, rail or multimodal transport. Send origin, destination and cargo details to Lightex Cargo.",
        ),
    })


def quote_success(request, public_id):
    quote_obj = get_object_or_404(QuoteRequest, public_id=public_id)
    response = render(request, "shipments/quote_success.html", {
        "quote": quote_obj,
        **base_seo(request, title="Quote Request Received | Lightex Cargo", description="Your freight quote request has been received.", noindex=True),
    })
    response["Cache-Control"] = "no-store, private"
    return response


@login_required
def shipment_detail(request, tracking_number):
    visible_events = ShipmentEvent.objects.filter(is_customer_visible=True)
    shipment = get_object_or_404(
        Shipment.objects.filter(user=request.user).prefetch_related(Prefetch("events", queryset=visible_events), "documents"),
        tracking_number=tracking_number,
    )
    return render(request, "shipments/customer_shipment_detail.html", {
        "shipment": shipment,
        **base_seo(request, title=f"Shipment {shipment.tracking_number} | My Lightex", description="Private shipment details.", noindex=True),
    })


@login_required
def quote_detail(request, public_id):
    quote_obj = get_object_or_404(QuoteRequest, user=request.user, public_id=public_id)
    return render(request, "shipments/customer_quote_detail.html", {
        "quote": quote_obj,
        **base_seo(request, title=f"Quote {quote_obj.reference} | My Lightex", description="Private freight quote details.", noindex=True),
    })


@login_required
def document_download(request, pk):
    document = get_object_or_404(ShipmentDocument.objects.select_related("shipment"), pk=pk, shipment__user=request.user, is_customer_visible=True)
    response = FileResponse(document.file.open("rb"), as_attachment=True, filename=document.file.name.rsplit("/", 1)[-1])
    response["Cache-Control"] = "private, no-store"
    return response


@require_GET
def tracking_api(request):
    if not rate_limit(request, "tracking-api", 120, 3600):
        return JsonResponse({"error": "rate_limit_exceeded"}, status=429, headers={"Retry-After": "3600"})
    value = request.GET.get("tracking_number", "").strip()
    if not value:
        return JsonResponse({"error": "tracking_number is required"}, status=400)
    shipment = _find_public_shipment(value)
    if not shipment:
        return JsonResponse({"error": "Shipment not found"}, status=404)
    response = JsonResponse({
        "tracking_number": shipment.tracking_number,
        "mode": shipment.get_mode_display(),
        "origin": shipment.origin,
        "destination": shipment.destination,
        "current_location": shipment.current_location,
        "status": shipment.get_status_display(),
        "status_code": shipment.status,
        "progress_percent": shipment.progress_percent,
        "eta": shipment.eta.isoformat() if shipment.eta else None,
        "events": [
            {
                "type": e.event_type,
                "status": e.status,
                "location": e.location,
                "description": e.description,
                "occurred_at": e.occurred_at.isoformat(),
            }
            for e in shipment.events.all()
        ],
    })
    response["Cache-Control"] = "no-store"
    return response


@require_POST
def quote_api(request):
    if not rate_limit(request, "quote-api", 20, 3600):
        return JsonResponse({"error": "rate_limit_exceeded"}, status=429, headers={"Retry-After": "3600"})
    if request.content_type == "application/json":
        try:
            data = json.loads(request.body.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            return JsonResponse({"error": "invalid_json"}, status=400)
    else:
        data = request.POST
    form = QuoteForm(data)
    if not form.is_valid():
        return JsonResponse({"errors": form.errors.get_json_data()}, status=400)
    obj = form.save(commit=False)
    if request.user.is_authenticated:
        obj.user = request.user
    obj.source_page = request.headers.get("Referer", "")[:220]
    obj.save()
    response = JsonResponse({
        "reference": obj.reference,
        "public_id": str(obj.public_id),
        "status": obj.status,
        "success_url": request.build_absolute_uri(reverse("quote_success", kwargs={"public_id": obj.public_id})),
    }, status=201)
    response["Cache-Control"] = "no-store"
    return response
