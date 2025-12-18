from django.contrib import admin
from .models import Period


@admin.register(Period)
class PeriodAdmin(admin.ModelAdmin):
    list_display = (
        "title", "start_date", "end_date", "deadline", "is_active", "creator", "created_at"
    )
    list_filter = ("is_active", "start_date", "end_date", "created_at")
    search_fields = ("title", "creator__username", "creator__first_name", "creator__last_name")
    readonly_fields = ("creator", "created_at")
    list_editable = ("is_active",)
    date_hierarchy = "created_at"

    fieldsets = (
        ("Asosiy ma’lumotlar", {"fields": ("title", "start_date", "end_date")}),
        ("Hisobot topshirish", {"fields": ("deadline",)}),
        ("Holat", {"fields": ("is_active",)}),
        ("Texnik ma’lumotlar", {"fields": ("creator", "created_at")}),
    )

    def get_changeform_initial_data(self, request):
        """
        ADD form ochilganda creator'ni initial qilib beramiz (form rendering paytida xato bo'lmasin).
        """
        initial = super().get_changeform_initial_data(request)
        initial["creator"] = request.user.pk
        return initial

    def save_model(self, request, obj, form, change):
        """
        Saqlashda ham creator'ni 100% set qilamiz.
        """
        if not obj.creator_id:
            obj.creator = request.user
        super().save_model(request, obj, form, change)
