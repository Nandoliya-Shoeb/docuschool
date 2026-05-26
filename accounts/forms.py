"""
Accounts forms — Login, Registration, Password Reset
All forms include Gujarati labels and validation.
"""
import re

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError

USERNAME_RE = re.compile(r'^[a-z]+$')


class AdminLoginForm(forms.Form):
    """Admin login form — Username & Password."""
    username = forms.CharField(
        label='યુઝરનેમ',
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-input gu-input',
            'placeholder': 'તમારું યુઝરનેમ',
            'autocomplete': 'username',
            'required': True,
        })
    )
    password = forms.CharField(
        label='પાસવર્ડ',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input gu-input pr-12',
            'placeholder': 'તમારો પાસવર્ડ',
            'autocomplete': 'current-password',
            'required': True,
        })
    )


class TeacherLoginForm(forms.Form):
    """Teacher login form — Username & Password."""
    username = forms.CharField(
        label='યુઝરનેમ',
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-input gu-input',
            'placeholder': 'તમારું યુઝરનેમ',
            'autocomplete': 'username',
            'required': True,
        })
    )
    password = forms.CharField(
        label='પાસવર્ડ',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input gu-input pr-12',
            'placeholder': 'તમારો પાસવર્ડ',
            'autocomplete': 'current-password',
            'required': True,
        })
    )


class TeacherRegistrationForm(UserCreationForm):
    """Teacher self-registration form."""
    email = forms.EmailField(
        label='ઈમેલ',
        widget=forms.EmailInput(attrs={
            'class': 'form-input gu-input',
            'placeholder': 'તમારું ઈમેલ',
            'required': True,
        })
    )
    username = forms.CharField(
        label='યુઝરનેમ',
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-input gu-input',
            'placeholder': 'માત્ર a-z (દા.ત. rahul)',
            'pattern': '[a-z]+',
            'title': 'માત્ર a-z અક્ષરો',
            'autocapitalize': 'off',
            'autocomplete': 'username',
            'required': True,
        })
    )
    password1 = forms.CharField(
        label='પાસવર્ડ',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input gu-input',
            'placeholder': 'પાસવર્ડ',
            'required': True,
        })
    )
    password2 = forms.CharField(
        label='પાસવર્ડ ફરીથી પુષ્ટિ કરો',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input gu-input',
            'placeholder': 'પાસવર્ડ ફરીથી લખો',
            'required': True,
        })
    )

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')

    def clean_email(self):
        """Check if email already exists."""
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError('આ ઈમેલ પહેલેથી નોંધાયેલ છે.')
        return email

    def clean_username(self):
        """Lowercase a-z only; no numbers or special characters."""
        username = (self.cleaned_data.get('username') or '').strip().lower()
        if len(username) < 3:
            raise ValidationError('યુઝરનેમ ઓછામાં 3 અક્ષર (a-z) હોવા જોઈએ.')
        if not USERNAME_RE.match(username):
            raise ValidationError('માત્ર a-z અક્ષરો માન્ય છે.')
        if User.objects.filter(username=username).exists():
            raise ValidationError('આ યુઝરનેમ પહેલેથી ધરી શકાયેલ છે.')
        return username

    def save(self, commit=True):
        """Create teacher user (not staff)."""
        user = super().save(commit=False)
        user.is_staff = False
        if commit:
            user.save()
        return user


class SignupOtpForm(forms.Form):
    """6-digit OTP after signup."""
    otp = forms.CharField(
        label='OTP',
        min_length=6,
        max_length=6,
        widget=forms.TextInput(attrs={
            'class': 'form-input gu-input login-input text-center tracking-widest text-lg',
            'placeholder': '000000',
            'inputmode': 'numeric',
            'pattern': '[0-9]{6}',
            'maxlength': '6',
            'autocomplete': 'one-time-code',
            'required': True,
        }),
    )

    def clean_otp(self):
        otp = self.cleaned_data.get('otp', '').strip()
        if not otp.isdigit() or len(otp) != 6:
            raise ValidationError('6 અંકનો OTP લખો.')
        return otp


class PasswordResetForm(forms.Form):
    """Password reset form — Email lookup."""
    email = forms.EmailField(
        label='ઈમેલ પતો',
        widget=forms.EmailInput(attrs={
            'class': 'form-input gu-input',
            'placeholder': 'તમારું ઈમેલ પતો',
            'required': True,
        })
    )

    def clean_email(self):
        """Check if email exists in system."""
        email = self.cleaned_data.get('email')
        if not User.objects.filter(email=email).exists():
            raise ValidationError('આ ઈમેલ આપણા સિસ્ટમમાં નથી.')
        return email


class PasswordResetConfirmForm(forms.Form):
    """Password reset confirmation form."""
    password1 = forms.CharField(
        label='નવો પાસવર્ડ',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input gu-input',
            'placeholder': 'નવો પાસવર્ડ',
            'required': True,
        })
    )
    password2 = forms.CharField(
        label='નવો પાસવર્ડ ફરીથી પુષ્ટિ કરો',
        widget=forms.PasswordInput(attrs={
            'class': 'form-input gu-input',
            'placeholder': 'નવો પાસવર્ડ ફરીથી લખો',
            'required': True,
        })
    )

    def clean(self):
        """Validate password match."""
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')

        if password1 and password2 and password1 != password2:
            raise ValidationError('પાસવર્ડ મેળ નથી ખાતા.')
        return cleaned_data
