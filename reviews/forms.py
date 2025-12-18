from django import forms
from .models import Review

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ("score", "comment")
        widgets = {
            "score": forms.NumberInput(attrs={"class": "form-control", "min": 0, "max": 100}),
            "comment": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
        }

    def clean_score(self):
        s = self.cleaned_data.get("score")
        if s is None:
            raise forms.ValidationError("Baho majburiy.")
        if not (0 <= s <= 100):
            raise forms.ValidationError("Baho 0 dan 100 gacha bo‘lishi kerak.")
        return s
