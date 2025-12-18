from django.conf import settings
from django.db import models
from django.utils import timezone


class Period(models.Model):
    # Masalan: "II chorak (2025-yanvar-mart)"
    title = models.CharField(max_length=255)

    # Period oralig'i
    start_date = models.DateField()
    end_date = models.DateField()

    # Deadline (hisobot topshirish oxiri)
    deadline = models.DateTimeField()

    # Aktiv/aktiv emas
    is_active = models.BooleanField(default=False)

    # Kim yaratgan (admin/superuser)
    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_periods",
    )

    # Avtomatik yaratilgan vaqt
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
