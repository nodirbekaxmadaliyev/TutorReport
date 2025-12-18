from django.db import models


class Direction(models.Model):
    short_name = models.CharField(
        max_length=50,
        unique=True,
        verbose_name="Qisqacha nomi"
    )
    full_name = models.CharField(
        blank=True,
        null=True,
        max_length=255,
        verbose_name="To‘liq nomi"
    )
    tasks = models.TextField(

        verbose_name="Vazifalari"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Yaratilgan vaqt"
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Yangilangan vaqt"
    )

    class Meta:
        verbose_name = "Yo‘nalish"
        verbose_name_plural = "Yo‘nalishlar"
        ordering = ["short_name"]

    def __str__(self):
        return self.short_name
