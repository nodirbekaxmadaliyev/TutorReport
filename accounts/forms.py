from django import forms
from django.contrib.auth.forms import UserChangeForm
from django.core.exceptions import ValidationError

from .models import User


class AdminUserCreationForm(forms.ModelForm):
    """
    Admin panelda oddiy user yaratish uchun.
    Username/password kiritilmaydi:
      - username: ism.familiya.id (model save() ichida)
      - password: 12345678 (model save() yoki shu yerda set qilamiz)
    """
    class Meta:
        model = User
        fields = ("first_name", "middle_name", "last_name", "role", "email", "image", "is_active", "is_staff")

    def clean(self):
        cleaned = super().clean()

        # majburiylar (modelda ham majburiy, lekin admin formda aniq qilib qo‘yamiz)
        if not cleaned.get("first_name"):
            raise ValidationError("First name majburiy.")
        if not cleaned.get("last_name"):
            raise ValidationError("Last name majburiy.")
        if not cleaned.get("role"):
            raise ValidationError("Role majburiy.")
        if not cleaned.get("image"):
            raise ValidationError("Image majburiy.")

        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)

        # oddiy user uchun default parol
        # (superuser yaratish admin panelda odatda shu form bilan qilinmaydi)
        if not user.is_superuser:
            user.set_password("12345678")

        if commit:
            user.save()
        return user


class AdminUserChangeForm(UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User
        fields = "__all__"
