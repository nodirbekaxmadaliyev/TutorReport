from django import forms
from django.forms import inlineformset_factory
from .models import Report, ReportImage


class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ("direction", "period", "comment", "file")
        widgets = {
            "direction": forms.Select(attrs={"class": "form-select"}),
            "period": forms.Select(attrs={"class": "form-select"}),
            "comment": forms.Textarea(attrs={"class": "form-control", "rows": 5}),
            "file": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # ✅ faqat aktiv choraklar ko‘rinsin
        self.fields["period"].queryset = self.fields["period"].queryset.filter(is_active=True)
        self.fields["file"].widget.clear_checkbox_label = "Faylni o‘chirish"

    def clean_period(self):
        p = self.cleaned_data.get("period")
        if p and not getattr(p, "is_active", True):
            raise forms.ValidationError("Bu chorak aktiv emas. Hisobot yaratib bo‘lmaydi.")
        return p



class ReportImageForm(forms.ModelForm):
    class Meta:
        model = ReportImage
        fields = ("image",)
        widgets = {
            "image": forms.ClearableFileInput(attrs={"class": "form-control", "accept": "image/*"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["image"].required = False



ReportImageFormSet = inlineformset_factory(
    Report,
    ReportImage,
    form=ReportImageForm,
    extra=3,          # boshlanishida 3 ta input (xohlasangiz 1 qiling)
    can_delete=True,
)
