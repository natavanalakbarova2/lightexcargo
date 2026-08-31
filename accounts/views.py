from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from core.seo import base_seo
from .forms import ProfileForm, RegisterForm
from .models import CustomerProfile


def register(request):
    if request.user.is_authenticated:
        return redirect("dashboard")
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Your My Lightex account is ready.")
            return redirect("dashboard")
    else:
        form = RegisterForm()
    return render(request, "registration/register.html", {
        "form": form,
        **base_seo(request, title="Create My Lightex Account", description="Create a secure Lightex Cargo customer account.", noindex=True),
    })


@login_required
def dashboard(request):
    shipments = request.user.shipments.prefetch_related("events").order_by("-created_at")
    quotes = request.user.quote_requests.order_by("-created_at")
    context = {
        "shipments": shipments[:20],
        "quotes": quotes[:20],
        "shipment_count": shipments.count(),
        "active_shipment_count": shipments.exclude(status__in=["delivered", "cancelled"]).count(),
        "quote_count": quotes.count(),
        "open_quote_count": quotes.filter(status__in=["new", "reviewing", "quoted"]).count(),
        **base_seo(request, title="My Lightex Dashboard", description="Customer shipment and quote dashboard.", noindex=True),
    }
    return render(request, "accounts/dashboard.html", context)


@login_required
def profile(request):
    profile_obj, _ = CustomerProfile.objects.get_or_create(user=request.user)
    initial = {
        "first_name": request.user.first_name,
        "last_name": request.user.last_name,
        "company": profile_obj.company,
        "phone": profile_obj.phone,
        "job_title": profile_obj.job_title,
        "country": profile_obj.country,
        "preferred_language": profile_obj.preferred_language,
        "email_shipment_updates": profile_obj.email_shipment_updates,
        "email_quote_updates": profile_obj.email_quote_updates,
    }
    if request.method == "POST":
        form = ProfileForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            request.user.first_name = data["first_name"]
            request.user.last_name = data["last_name"]
            request.user.save(update_fields=["first_name", "last_name"])
            for field in ["company", "phone", "job_title", "country", "preferred_language", "email_shipment_updates", "email_quote_updates"]:
                setattr(profile_obj, field, data[field])
            profile_obj.save()
            messages.success(request, "Profile settings updated.")
            return redirect("profile")
    else:
        form = ProfileForm(initial=initial)
    return render(request, "accounts/profile.html", {
        "form": form,
        "profile": profile_obj,
        **base_seo(request, title="My Profile | Lightex Cargo", description="Manage your My Lightex profile.", noindex=True),
    })
