from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from core.forms import StyledFormMixin
from core.utils import PHONE_RE
from .models import CustomerProfile


class EmailAuthenticationForm(StyledFormMixin, AuthenticationForm):
    username = forms.EmailField(label="Email", widget=forms.EmailInput(attrs={"autocomplete": "email", "placeholder": "name@company.com"}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={"autocomplete": "current-password", "placeholder": "Password"}))

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()


class RegisterForm(StyledFormMixin, UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={"autocomplete": "email"}))
    first_name = forms.CharField(max_length=80, required=True, widget=forms.TextInput(attrs={"autocomplete": "given-name"}))
    last_name = forms.CharField(max_length=80, required=False, widget=forms.TextInput(attrs={"autocomplete": "family-name"}))
    company = forms.CharField(max_length=160, required=False, widget=forms.TextInput(attrs={"autocomplete": "organization"}))
    phone = forms.CharField(max_length=50, required=False, widget=forms.TextInput(attrs={"autocomplete": "tel", "inputmode": "tel"}))
    consent = forms.BooleanField(required=True, label="I agree to the Terms and Privacy Policy.")

    class Meta:
        model = User
        fields = ["first_name", "last_name", "email", "company", "phone", "password1", "password2", "consent"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean_phone(self):
        value = self.cleaned_data.get("phone", "").strip()
        if value and not PHONE_RE.match(value):
            raise forms.ValidationError("Enter a valid phone number.")
        return value

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data["email"].strip().lower()
        user.email = user.username
        if commit:
            user.save()
            CustomerProfile.objects.update_or_create(
                user=user,
                defaults={"company": self.cleaned_data.get("company", ""), "phone": self.cleaned_data.get("phone", "")},
            )
        return user


class ProfileForm(StyledFormMixin, forms.Form):
    first_name = forms.CharField(max_length=80)
    last_name = forms.CharField(max_length=80, required=False)
    company = forms.CharField(max_length=160, required=False)
    phone = forms.CharField(max_length=50, required=False)
    job_title = forms.CharField(max_length=120, required=False)
    country = forms.CharField(max_length=100, required=False)
    preferred_language = forms.ChoiceField(choices=CustomerProfile._meta.get_field("preferred_language").choices)
    email_shipment_updates = forms.BooleanField(required=False)
    email_quote_updates = forms.BooleanField(required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style_fields()

    def clean_phone(self):
        value = self.cleaned_data.get("phone", "").strip()
        if value and not PHONE_RE.match(value):
            raise forms.ValidationError("Enter a valid phone number.")
        return value
