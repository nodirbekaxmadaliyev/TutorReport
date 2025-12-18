from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin
from django.utils.safestring import mark_safe
from django.utils.translation import gettext_lazy as _

from .models import User
from .forms import AdminUserCreationForm, AdminUserChangeForm


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    # MUHIM: add/edit form’larni almashtiramiz
    add_form = AdminUserCreationForm
    form = AdminUserChangeForm
    model = User

    list_display = ("id", "avatar_preview", "username", "first_name", "last_name", "role", "is_active", "is_staff")
    list_filter = ("role", "is_active", "is_staff", "is_superuser", "groups")
    search_fields = ("username", "first_name", "last_name", "email")
    ordering = ("-id",)
    filter_horizontal = ("groups", "user_permissions")

    readonly_fields = ("avatar_preview", "last_login", "date_joined")

    fieldsets = (
        (_("Asosiy"), {"fields": ("username", "password", "role")}),
        (_("Shaxsiy"), {"fields": ("first_name", "middle_name", "last_name", "email", "image", "avatar_preview")}),
        (_("Ruxsatlar"), {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        (_("Vaqtlar"), {"fields": ("last_login", "date_joined")}),
    )

    # Add sahifada username/password ko‘rsatmaymiz (avtomatik bo‘ladi)
    add_fieldsets = (
        (_("Yangi foydalanuvchi yaratish"), {
            "classes": ("wide",),
            "fields": ("first_name", "middle_name", "last_name", "role", "email", "image", "is_active", "is_staff"),
            "description": "Username avtomatik: ism.familiya.id | Parol avtomatik: 12345678",
        }),
    )

    def avatar_preview(self, obj: User):
        if obj.image and hasattr(obj.image, "url"):
            return mark_safe(
                f'<img src="{obj.image.url}" style="width:40px;height:40px;border-radius:12px;object-fit:cover;border:1px solid rgba(0,0,0,.15);" />'
            )
        return "—"
    avatar_preview.short_description = "Rasm"
