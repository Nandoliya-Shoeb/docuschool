from django import forms
from .models import SchoolSettings

class SchoolSettingsForm(forms.ModelForm):
    class Meta:
        model = SchoolSettings
        exclude = ['teacher']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-input gu-input'})
