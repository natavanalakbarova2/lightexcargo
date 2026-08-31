import re

from django import forms

from .models import ContactMessage
from .utils import PHONE_RE


class StyledFormMixin:
    def _style_fields(self):
        for name, field in self.fields.items():
            cls = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = f"form-control {cls}".strip()
            if field.required:
                field.widget.attrs["aria-required"] = "true"


class ContactForm(StyledFormMixin, forms.ModelForm):
    website = forms.CharField(required=False, widget=forms.HiddenInput, label="")
    consent = forms.BooleanField(required=True, label="I agree that Lightex Cargo may use these details to respond to my request.")

    class Meta:
        model = ContactMessage
        fields = ["name", "email", "phone", "company", "subject", "message", "consent"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Full name", "autocomplete": "name"}),
            "email": forms.EmailInput(attrs={"placeholder": "Email address", "autocomplete": "email"}),
            "phone": forms.TextInput(attrs={"placeholder": "+994 ...", "autocomplete": "tel", "inputmode": "tel"}),
            "company": forms.TextInput(attrs={"placeholder": "Company", "autocomplete": "organization"}),
            "subject": forms.TextInput(attrs={"placeholder": "How can we help?"}),
            "message": forms.Textarea(attrs={"placeholder": "Tell us about your shipment or request", "rows": 6}),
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
        if value and not PHONE_RE.match(value):
            raise forms.ValidationError("Enter a valid phone number.")
        return value

    def clean_message(self):
        value = self.cleaned_data["message"].strip()
        if len(value) < 10:
            raise forms.ValidationError("Please provide a little more detail so we can help you properly.")
        return value
