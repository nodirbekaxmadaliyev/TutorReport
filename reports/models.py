from django.conf import settings
from django.db import models
from django.core.validators import FileExtensionValidator

from periods.models import Period
from directions.models import Direction


def report_file_path(instance, filename):
    return f"reports/files/{instance.creator_id}/{filename}"


def report_image_path(instance, filename):
    return f"reports/images/{instance.report.creator_id}/{filename}"


class Report(models.Model):
    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="reports",
        verbose_name="Yaratuvchi (Tutor)",
    )
    direction = models.ForeignKey(Direction, on_delete=models.PROTECT, related_name="reports", verbose_name="Yo‘nalishi")
    period = models.ForeignKey(Period, on_delete=models.PROTECT, related_name="reports", verbose_name="Choragi")

    # "Xisobot" = sharh
    comment = models.TextField(blank=True, verbose_name="Hisobot (Sharh)")

    # Fayl (bitta) — almashtirilsa eski fayl o‘chadi (signal orqali)
    file = models.FileField(
        upload_to=report_file_path,
        blank=True,
        null=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=[
                    # pdf
                    "pdf",
                    # word/rtf
                    "doc", "docx", "rtf",
                    # archive
                    "zip", "rar", "7z", "tar", "gz", "tgz", "bz2", "xz",
                    # iOS/Mac ehtimoliy (ixtiyoriy qabul)
                    "pages",
                ]
            )
        ],
        verbose_name="Fayl (PDF/Word/Arxiv)",
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan vaqt")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Yangilangan vaqt")

    class Meta:
        verbose_name = "Hisobot"
        verbose_name_plural = "Hisobotlar"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.creator} • {self.period} • {self.direction}"

    @property
    def average_score(self):
        # Baholash bo‘limi kelganda shu yerda hisoblaymiz.
        return None


class ReportImage(models.Model):
    report = models.ForeignKey(Report, on_delete=models.CASCADE, related_name="images", verbose_name="Hisobot")
    image = models.ImageField(
        upload_to=report_image_path,
        validators=[FileExtensionValidator(allowed_extensions=["jpg", "jpeg", "png", "webp", "gif"])],
        verbose_name="Rasm",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Hisobot rasmi"
        verbose_name_plural = "Hisobot rasmlari"

    def __str__(self):
        return f"Image #{self.pk} for report #{self.report_id}"
