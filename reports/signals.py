import os
from django.db.models.signals import pre_save, post_delete
from django.dispatch import receiver

from .models import Report, ReportImage


def _safe_delete_file(field_file):
    try:
        if field_file and field_file.name and os.path.isfile(field_file.path):
            os.remove(field_file.path)
    except Exception:
        pass


@receiver(pre_save, sender=Report)
def report_file_replace_delete_old(sender, instance: Report, **kwargs):
    if not instance.pk:
        return
    try:
        old = Report.objects.get(pk=instance.pk)
    except Report.DoesNotExist:
        return

    # file almashtirilsa eski faylni o‘chir
    if old.file and old.file != instance.file:
        _safe_delete_file(old.file)


@receiver(post_delete, sender=Report)
def report_delete_file(sender, instance: Report, **kwargs):
    # report o‘chsa file ham o‘chsin
    if instance.file:
        _safe_delete_file(instance.file)


@receiver(post_delete, sender=ReportImage)
def report_image_delete_file(sender, instance: ReportImage, **kwargs):
    # rasm o‘chsa fayli ham o‘chsin
    if instance.image:
        _safe_delete_file(instance.image)
