from django import forms
from .models import Period


class PeriodForm(forms.ModelForm):
    class Meta:
        model = Period
        fields = ("title", "start_date", "end_date", "deadline", "is_active")
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),

            # Date pickers
            "start_date": forms.TextInput(attrs={"class": "form-control js-date", "autocomplete": "off"}),
            "end_date": forms.TextInput(attrs={"class": "form-control js-date", "autocomplete": "off"}),

            # Datetime picker
            "deadline": forms.TextInput(attrs={"class": "form-control js-datetime", "autocomplete": "off"}),

            "is_active": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
