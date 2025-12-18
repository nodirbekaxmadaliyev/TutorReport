from django.contrib import admin
from .models import Direction


@admin.register(Direction)
class DirectionAdmin(admin.ModelAdmin):
    list_display = (
        "short_name",
        "full_name",
        "created_at",
    )

    list_filter = ("created_at",)
    search_fields = ("short_name", "full_name")
    ordering = ("short_name",)

    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        ("Asosiy ma’lumotlar", {
            "fields": ("short_name", "full_name")
        }),
        ("Vazifalar", {
            "fields": ("tasks",),
            "classes": ("collapse",),
        }),
        ("Texnik ma’lumotlar", {
            "fields": ("created_at", "updated_at"),
            "classes": ("collapse",),
        }),
    )
