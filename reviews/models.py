from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator

from reports.models import Report


class Review(models.Model):
    report = models.ForeignKey(
        Report,
        on_delete=models.CASCADE,
        related_name="reviews",
        verbose_name="Hisobot"
    )
    reviewer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reviews",
        verbose_name="Komissiya a’zosi"
    )
    score = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        verbose_name="Baho (0-100)"
    )
    comment = models.TextField(blank=True, verbose_name="Sharh")

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Yangilangan")

    class Meta:
        verbose_name = "Baho"
        verbose_name_plural = "Baholar"
        ordering = ["-updated_at"]
        constraints = [
            models.UniqueConstraint(fields=["report", "reviewer"], name="unique_review_per_user_per_report")
        ]

    def __str__(self):
        return f"{self.reviewer} -> {self.report} = {self.score}"
