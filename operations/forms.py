from django import forms

from core.forms import StyledFormMixin
from core.models import ContactMessage
from shipments.models import QuoteRequest, Shipment


class ShipmentOpsForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Shipment
        fields = ["status", "current_location", "carrier", "vessel_flight_train", "departure_at", "eta", "delivered_at", "is_public_tracking_enabled", "notes"]
        widgets = {
            "departure_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "eta": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "delivered_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "notes": forms.Textarea(attrs={"rows": 5}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()


class QuoteOpsForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = QuoteRequest
        fields = ["status", "quoted_price", "quoted_currency", "quote_valid_until", "public_notes", "internal_notes"]
        widgets = {
            "quote_valid_until": forms.DateInput(attrs={"type": "date"}),
            "public_notes": forms.Textarea(attrs={"rows": 5}),
            "internal_notes": forms.Textarea(attrs={"rows": 6}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()


class MessageOpsForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ["status", "priority", "internal_notes"]
        widgets = {"internal_notes": forms.Textarea(attrs={"rows": 6})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()
