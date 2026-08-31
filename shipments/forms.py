from datetime import date

from django import forms

from core.forms import StyledFormMixin
from core.utils import PHONE_RE
from .models import QuoteRequest


class TrackingForm(StyledFormMixin, forms.Form):
    tracking_number = forms.CharField(
        max_length=80,
        widget=forms.TextInput(
            attrs={
                "placeholder": "Tracking / BL / AWB / Lightex Reference",
                "autocomplete": "off",
                "spellcheck": "false",
            }
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()

    def clean_tracking_number(self):
        value = " ".join(self.cleaned_data["tracking_number"].strip().split())
        if len(value) < 4:
            raise forms.ValidationError("Enter a valid shipment reference.")
        return value


class QuoteForm(StyledFormMixin, forms.ModelForm):
    website = forms.CharField(required=False, widget=forms.HiddenInput, label="")
    consent = forms.BooleanField(
        required=True,
        label="I agree that Lightex Cargo may process these details to prepare and follow up on my freight quotation.",
    )

    class Meta:
        model = QuoteRequest
        fields = [
            "origin", "destination", "pickup_address", "delivery_address", "mode", "load_type",
            "cargo_type", "hs_code", "incoterm", "ready_date", "pieces", "weight_kg", "volume_m3",
            "length_cm", "width_cm", "height_cm", "is_dangerous_goods", "is_temperature_controlled",
            "full_name", "email", "phone", "company", "details", "consent",
        ]
        widgets = {
            "origin": forms.TextInput(attrs={"placeholder": "Shanghai, China", "autocomplete": "off"}),
            "destination": forms.TextInput(attrs={"placeholder": "Baku, Azerbaijan", "autocomplete": "off"}),
            "pickup_address": forms.TextInput(attrs={"placeholder": "Optional pickup address"}),
            "delivery_address": forms.TextInput(attrs={"placeholder": "Optional delivery address"}),
            "cargo_type": forms.TextInput(attrs={"placeholder": "e.g. electronics, machinery, textiles"}),
            "hs_code": forms.TextInput(attrs={"placeholder": "Optional HS code", "inputmode": "numeric"}),
            "incoterm": forms.TextInput(attrs={"placeholder": "e.g. EXW, FOB, FCA, DAP", "maxlength": "12"}),
            "ready_date": forms.DateInput(attrs={"type": "date"}),
            "pieces": forms.NumberInput(attrs={"min": "1", "step": "1"}),
            "weight_kg": forms.NumberInput(attrs={"placeholder": "1000", "step": "0.01", "min": "0"}),
            "volume_m3": forms.NumberInput(attrs={"placeholder": "2.5", "step": "0.001", "min": "0"}),
            "length_cm": forms.NumberInput(attrs={"placeholder": "Length", "step": "0.01", "min": "0"}),
            "width_cm": forms.NumberInput(attrs={"placeholder": "Width", "step": "0.01", "min": "0"}),
            "height_cm": forms.NumberInput(attrs={"placeholder": "Height", "step": "0.01", "min": "0"}),
            "full_name": forms.TextInput(attrs={"placeholder": "Full name", "autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"placeholder": "name@company.com", "autocomplete": "email"}),
            "phone": forms.TextInput(attrs={"placeholder": "+994 ...", "autocomplete": "tel", "inputmode": "tel"}),
            "company": forms.TextInput(attrs={"placeholder": "Company name", "autocomplete": "organization"}),
            "details": forms.Textarea(attrs={"placeholder": "Cargo dimensions, commodity details, required delivery date, special handling, or other notes...", "rows": 6}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()

    def clean_website(self):
        value = self.cleaned_data.get("website", "")
        if value:
            raise forms.ValidationError("Unable to submit this form.")
        return value

    def clean_phone(self):
        value = self.cleaned_data.get("phone", "").strip()
        if not PHONE_RE.match(value):
            raise forms.ValidationError("Enter a valid phone number.")
        return value

    def clean_incoterm(self):
        value = self.cleaned_data.get("incoterm", "").strip().upper()
        if value and len(value) not in {3, 4}:
            raise forms.ValidationError("Enter a standard Incoterm such as EXW, FOB, FCA, CPT, DAP or DDP.")
        return value

    def clean_ready_date(self):
        value = self.cleaned_data.get("ready_date")
        if value and value < date.today():
            raise forms.ValidationError("Ready date cannot be in the past.")
        return value

    def clean(self):
        cleaned = super().clean()
        weight = cleaned.get("weight_kg")
        volume = cleaned.get("volume_m3")
        if weight is None and volume is None:
            self.add_error("weight_kg", "Enter weight or volume so we can estimate the freight requirement.")
            self.add_error("volume_m3", "Enter weight or volume so we can estimate the freight requirement.")
        dimensions = [cleaned.get("length_cm"), cleaned.get("width_cm"), cleaned.get("height_cm")]
        if any(v is not None for v in dimensions) and not all(v is not None for v in dimensions):
            for field in ("length_cm", "width_cm", "height_cm"):
                if cleaned.get(field) is None:
                    self.add_error(field, "Complete all three dimensions or leave all dimensions blank.")
        return cleaned
