import re
from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()


class TutorForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("first_name", "last_name", "middle_name", "phone", "image")

    def clean_phone(self):
        phone = self.cleaned_data.get("phone", "")

        # 1) Barcha probel, -, (, ) ni olib tashlaymiz
        phone = re.sub(r"[^\d+]", "", phone)

        # 2) +998 bilan boshlanishi shart
        if not phone.startswith("+998"):
            raise forms.ValidationError("Telefon raqam +998 bilan boshlanishi kerak.")

        # 3) Uzunlik tekshiruvi (aniq 13)
        if len(phone) != 13:
            raise forms.ValidationError("Telefon raqam +998XXXXXXXXX ko‘rinishida bo‘lishi kerak.")

        # 4) + dan keyin faqat raqam bo‘lishi kerak
        if not phone[1:].isdigit():
            raise forms.ValidationError("Telefon raqam faqat raqamlardan iborat bo‘lishi kerak.")

        return phone
