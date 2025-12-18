from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect, get_object_or_404
from django.views.generic import ListView, DetailView, CreateView, UpdateView, View

from periods.models import Period
from directions.models import Direction
from .models import Report
from .forms import ReportForm, ReportImageFormSet
from reviews.models import Review
from django.db.models import Q, Avg
from django.db.models import Avg
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import DetailView

from django.db.models import Avg
from django.views.generic import DetailView
from django.contrib.auth.mixins import LoginRequiredMixin

from reports.models import Report
from reviews.models import Review


class ReportDetailView(LoginRequiredMixin, DetailView):
    model = Report
    template_name = "reports/report_detail.html"
    context_object_name = "report"

    def get_queryset(self):
        user = self.request.user
        qs = (
            Report.objects
            .select_related("creator", "period", "direction")
            .prefetch_related("images")
        )
        if is_tutor(user) and not is_admin(user):
            qs = qs.filter(creator=user)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        report = self.object

        # Baholar ro'yxati: kim, qachon, baho (va modal uchun hammasi)
        reviews_qs = (
            Review.objects
            .filter(report_id=report.id)
            .select_related("reviewer")
            .order_by("-updated_at", "-created_at")
        )

        ctx["reviews"] = reviews_qs
        ctx["reviews_count"] = reviews_qs.count()
        ctx["avg_score"] = reviews_qs.aggregate(avg=Avg("score"))["avg"]

        return ctx

def is_admin(user):
    return user.is_superuser or getattr(user, "role", None) == "admin"

def is_commission(user):
    return getattr(user, "role", None) == "commission"

def is_tutor(user):
    return getattr(user, "role", None) == "tutor"


class ReportListView(LoginRequiredMixin, ListView):
    template_name = "reports/report_list.html"
    context_object_name = "reports"
    paginate_by = 10

    def get_queryset(self):
        user = self.request.user
        qs = Report.objects.select_related(
            "creator", "period", "direction"
        ).prefetch_related("images")

        # tutor faqat o'zini ko'radi
        if is_tutor(user) and not is_admin(user):
            qs = qs.filter(creator=user)

        # filterlar
        tutor_q = (self.request.GET.get("tutor") or "").strip()
        period_id = (self.request.GET.get("period") or "").strip()
        direction_id = (self.request.GET.get("direction") or "").strip()

        if tutor_q:
            qs = qs.filter(
                Q(creator__first_name__icontains=tutor_q) |
                Q(creator__last_name__icontains=tutor_q) |
                Q(creator__middle_name__icontains=tutor_q)
            )

        if period_id.isdigit():
            qs = qs.filter(period_id=int(period_id))

        if direction_id.isdigit():
            qs = qs.filter(direction_id=int(direction_id))

        # 🔥 O'RTACHA BAHO
        qs = qs.annotate(
            avg_score=Avg("reviews__score")
        )

        return qs.order_by("-created_at")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        # dropdownlar
        ctx["periods"] = Period.objects.all().order_by("-created_at")
        ctx["directions"] = Direction.objects.all().order_by("short_name")

        # filter values
        ctx["tutor_val"] = (self.request.GET.get("tutor") or "").strip()
        ctx["period_val"] = (self.request.GET.get("period") or "").strip()
        ctx["direction_val"] = (self.request.GET.get("direction") or "").strip()

        # pagination querystring
        qd = self.request.GET.copy()
        qd.pop("page", None)
        ctx["qs"] = qd.urlencode()

        # role flags
        user = self.request.user
        ctx["is_admin"] = is_admin(user)
        ctx["is_commission"] = is_commission(user)
        ctx["is_tutor"] = is_tutor(user)

        # 🔥 YANGI QISM — baholangan hisobotlar IDlari
        ctx["reviewed_report_ids"] = set()

        if user.is_authenticated and (ctx["is_admin"] or ctx["is_commission"]):
            page_reports = ctx["page_obj"].object_list  # hozirgi sahifadagi reportlar
            report_ids = [r.id for r in page_reports]

            ctx["reviewed_report_ids"] = set(
                Review.objects.filter(
                    reviewer_id=user.id,
                    report_id__in=report_ids
                ).values_list("report_id", flat=True)
            )

        return ctx


class ReportCreateView(LoginRequiredMixin, CreateView):
    model = Report
    form_class = ReportForm
    template_name = "reports/report_form.html"

    def dispatch(self, request, *args, **kwargs):
        # faqat tutor create qila oladi
        if not is_tutor(request.user):
            messages.error(request, "Hisobot yaratish faqat tutorlar uchun.")
            return redirect("reports")
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        if self.request.POST:
            ctx["formset"] = ReportImageFormSet(self.request.POST, self.request.FILES)
        else:
            ctx["formset"] = ReportImageFormSet()
        ctx["mode"] = "create"
        return ctx

    def form_valid(self, form):
        form.instance.creator = self.request.user  # ✅ yaratuvchi tutor
        ctx = self.get_context_data()
        formset = ctx["formset"]

        if not formset.is_valid():
            return self.form_invalid(form)

        # ✅ business rule: file yoki (comment + rasm)
        file_present = bool(form.cleaned_data.get("file"))
        comment = (form.cleaned_data.get("comment") or "").strip()

        # formsetdan real rasm soni (DELETE belgilanmaganlari)
        images_count = 0
        for f in formset.forms:
            if not hasattr(f, "cleaned_data"):
                continue
            if f.cleaned_data.get("DELETE"):
                continue
            if f.cleaned_data.get("image"):
                images_count += 1
            # mavjud instance saqlanayotgan bo‘lsa ham hisoblaymiz
            if f.instance and f.instance.pk and not f.cleaned_data.get("DELETE"):
                images_count += 1

        if not file_present:
            if images_count <= 0 or not comment:
                form.add_error("comment", "Fayl yuklanmagan bo‘lsa, kamida 1 ta rasm va sharh majburiy.")
                return self.form_invalid(form)

        self.object = form.save()
        formset.instance = self.object
        formset.save()

        messages.success(self.request, "Hisobot muvaffaqiyatli yaratildi.")
        return redirect("report_detail", pk=self.object.pk)

class ReportUpdateView(LoginRequiredMixin, UpdateView):
    model = Report
    form_class = ReportForm
    template_name = "reports/report_form.html"

    def dispatch(self, request, *args, **kwargs):
        # tutor faqat o'zini tahrirlaydi, admin/superuser ham tahrirlashi mumkin (xohlasangiz yopamiz)
        obj = self.get_object()
        if is_tutor(request.user) and obj.creator_id != request.user.id:
            messages.error(request, "Siz faqat o‘zingizning hisobotlaringizni tahrirlaysiz.")
            return redirect("reports")
        if is_commission(request.user):
            messages.error(request, "Komissiya a’zosi hisobotni tahrirlay olmaydi.")
            return redirect("reports")
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        qs = Report.objects.select_related("creator", "period", "direction").prefetch_related("images")
        user = self.request.user
        if is_tutor(user) and not is_admin(user):
            qs = qs.filter(creator=user)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        if self.request.POST:
            ctx["formset"] = ReportImageFormSet(self.request.POST, self.request.FILES, instance=self.object)
        else:
            ctx["formset"] = ReportImageFormSet(instance=self.object)
        ctx["mode"] = "update"
        return ctx

    def form_valid(self, form):
        ctx = self.get_context_data()
        formset = ctx["formset"]

        if not formset.is_valid():
            return self.form_invalid(form)

        new_file = form.cleaned_data.get("file")  # yangi yuklangan bo‘lsa shu yerda bo‘ladi
        has_file = bool(new_file) or bool(self.object.file)

        comment = (form.cleaned_data.get("comment") or "").strip()

        # ✅ rasmlar: mavjud rasmlar + delete qilinayotganlarini hisobga olamiz
        existing_ids = set(self.object.images.values_list("id", flat=True))
        deleted_ids = set()

        new_images_count = 0
        for f in formset.forms:
            if not hasattr(f, "cleaned_data"):
                continue

            if f.cleaned_data.get("DELETE") and f.instance and f.instance.pk:
                deleted_ids.add(f.instance.pk)

            if f.cleaned_data.get("image"):
                new_images_count += 1

        remaining_existing = len(existing_ids - deleted_ids)
        has_images = (remaining_existing > 0) or (new_images_count > 0)

        # ✅ Business rule: agar fayl yo‘q bo‘lsa => sharh + kamida 1 rasm shart
        if not has_file:
            if not comment or not has_images:
                form.add_error("comment", "Fayl bo‘lmasa, sharh va kamida 1 ta rasm majburiy.")
                return self.form_invalid(form)

        self.object = form.save()
        formset.save()

        messages.success(self.request, "Hisobot yangilandi.")
        return redirect("report_detail", pk=self.object.pk)

class ReportDeleteView(LoginRequiredMixin, View):
    def post(self, request, pk):
        report = get_object_or_404(Report, pk=pk)

        # tutor faqat o'zini o'chiradi; commission yo'q
        if is_commission(request.user):
            messages.error(request, "Komissiya a’zosi hisobot o‘chira olmaydi.")
            return redirect("reports")

        if is_tutor(request.user) and report.creator_id != request.user.id and not is_admin(request.user):
            messages.error(request, "Siz faqat o‘zingizning hisobotlaringizni o‘chirasiz.")
            return redirect("reports")

        report.delete()  # ReportImage cascade -> signal rasm fayllarini o‘chiradi; report file signal orqali o‘chadi
        messages.success(request, "Hisobot o‘chirildi.")
        return redirect("reports")

