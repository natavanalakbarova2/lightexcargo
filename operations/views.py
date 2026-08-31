from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from core.models import ContactMessage
from core.seo import base_seo
from shipments.models import QuoteRequest, Shipment
from .forms import MessageOpsForm, QuoteOpsForm, ShipmentOpsForm


def _paginate(request, qs, per_page=25):
    return Paginator(qs, per_page).get_page(request.GET.get("page"))


@staff_member_required

def dashboard(request):
    context = {
        "shipment_count": Shipment.objects.count(),
        "active_count": Shipment.objects.exclude(status__in=["delivered", "cancelled"]).count(),
        "exception_count": Shipment.objects.filter(status="exception").count(),
        "delivered_count": Shipment.objects.filter(status="delivered").count(),
        "new_quote_count": QuoteRequest.objects.filter(status="new").count(),
        "quoted_count": QuoteRequest.objects.filter(status="quoted").count(),
        "open_message_count": ContactMessage.objects.exclude(status="closed").count(),
        "recent_shipments": Shipment.objects.select_related("user")[:8],
        "recent_quotes": QuoteRequest.objects.select_related("user")[:8],
        "recent_messages": ContactMessage.objects.all()[:8],
        **base_seo(request, title="Lightex Control Center", description="Private staff operations dashboard.", noindex=True),
    }
    return render(request, "operations/dashboard.html", context)


@staff_member_required
def shipment_list(request):
    qs = Shipment.objects.select_related("user")
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    mode = request.GET.get("mode", "").strip()
    if q:
        qs = qs.filter(Q(tracking_number__icontains=q) | Q(external_reference__icontains=q) | Q(origin__icontains=q) | Q(destination__icontains=q) | Q(user__email__icontains=q))
    if status:
        qs = qs.filter(status=status)
    if mode:
        qs = qs.filter(mode=mode)
    return render(request, "operations/shipment_list.html", {
        "page_obj": _paginate(request, qs), "q": q, "selected_status": status, "selected_mode": mode,
        "status_choices": Shipment.STATUS_CHOICES, "mode_choices": Shipment.MODE_CHOICES,
        **base_seo(request, title="Shipments | Lightex Control", description="Private shipment operations.", noindex=True),
    })


@staff_member_required
def shipment_edit(request, pk):
    shipment = get_object_or_404(Shipment, pk=pk)
    if request.method == "POST":
        form = ShipmentOpsForm(request.POST, instance=shipment)
        if form.is_valid():
            form.save()
            messages.success(request, f"Shipment {shipment.tracking_number} updated.")
            return redirect("ops_shipment_edit", pk=shipment.pk)
    else:
        form = ShipmentOpsForm(instance=shipment)
    return render(request, "operations/shipment_edit.html", {
        "shipment": shipment, "form": form,
        **base_seo(request, title=f"{shipment.tracking_number} | Lightex Control", description="Private shipment operations.", noindex=True),
    })


@staff_member_required
def quote_list(request):
    qs = QuoteRequest.objects.select_related("user")
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    if q:
        qs = qs.filter(Q(reference__icontains=q) | Q(full_name__icontains=q) | Q(company__icontains=q) | Q(email__icontains=q) | Q(origin__icontains=q) | Q(destination__icontains=q))
    if status:
        qs = qs.filter(status=status)
    return render(request, "operations/quote_list.html", {
        "page_obj": _paginate(request, qs), "q": q, "selected_status": status, "status_choices": QuoteRequest.STATUS_CHOICES,
        **base_seo(request, title="Quote Requests | Lightex Control", description="Private quote operations.", noindex=True),
    })


@staff_member_required
def quote_edit(request, pk):
    quote = get_object_or_404(QuoteRequest, pk=pk)
    if request.method == "POST":
        form = QuoteOpsForm(request.POST, instance=quote)
        if form.is_valid():
            form.save()
            messages.success(request, f"Quote {quote.reference} updated.")
            return redirect("ops_quote_edit", pk=quote.pk)
    else:
        form = QuoteOpsForm(instance=quote)
    return render(request, "operations/quote_edit.html", {
        "quote": quote, "form": form,
        **base_seo(request, title=f"{quote.reference} | Lightex Control", description="Private quote operations.", noindex=True),
    })


@staff_member_required
def message_list(request):
    qs = ContactMessage.objects.all()
    q = request.GET.get("q", "").strip()
    status = request.GET.get("status", "").strip()
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(email__icontains=q) | Q(company__icontains=q) | Q(subject__icontains=q) | Q(message__icontains=q))
    if status:
        qs = qs.filter(status=status)
    return render(request, "operations/message_list.html", {
        "page_obj": _paginate(request, qs), "q": q, "selected_status": status, "status_choices": ContactMessage.STATUS_CHOICES,
        **base_seo(request, title="Customer Messages | Lightex Control", description="Private customer message operations.", noindex=True),
    })


@staff_member_required
def message_edit(request, pk):
    item = get_object_or_404(ContactMessage, pk=pk)
    if request.method == "POST":
        form = MessageOpsForm(request.POST, instance=item)
        if form.is_valid():
            form.save()
            messages.success(request, "Customer message updated.")
            return redirect("ops_message_edit", pk=item.pk)
    else:
        form = MessageOpsForm(instance=item)
    return render(request, "operations/message_edit.html", {
        "item": item, "form": form,
        **base_seo(request, title=f"Message from {item.name} | Lightex Control", description="Private customer message operations.", noindex=True),
    })
