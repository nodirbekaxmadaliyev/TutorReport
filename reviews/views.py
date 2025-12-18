from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import IntegrityError
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.views.generic import FormView, ListView

from reports.models import Report
from .models import Review
from .forms import ReviewForm
from .utils import is_admin, is_commission


class ReviewUpsertView(LoginRequiredMixin, FormView):
    template_name = "reviews/review_form.html"
    form_class = ReviewForm

    def dispatch(self, request, *args, **kwargs):
        if not (is_admin(request.user) or is_commission(request.user)):
            messages.error(request, "Baholash faqat komissiya, admin va superuser uchun.")
            return redirect("reports")
        return super().dispatch(request, *args, **kwargs)

    def get_report(self):
        return get_object_or_404(
            Report.objects.select_related("creator", "period", "direction").prefetch_related("images"),
            pk=self.kwargs["report_id"]
        )

    def get_review(self, report):
        return Review.objects.filter(report=report, reviewer=self.request.user).first()

    def get_initial(self):
        report = self.get_report()
        r = self.get_review(report)
        if r:
            return {"score": r.score, "comment": r.comment}
        return {}

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        report = self.get_report()
        ctx["report"] = report
        ctx["existing_review"] = self.get_review(report)
        ctx["can_edit"] = bool(getattr(report.period, "is_active", True))  # faqat active chorak
        return ctx

    def form_valid(self, form):
        report = self.get_report()

        # ✅ faqat active chorakda baholash/tahrirlash mumkin
        if not getattr(report.period, "is_active", True):
            messages.error(self.request, "Bu chorak aktiv emas. Baholab/tahrirlab bo‘lmaydi.")
            return redirect("reports")

        review = self.get_review(report)
        if review:
            # edit
            review.score = form.cleaned_data["score"]
            review.comment = form.cleaned_data.get("comment", "")
            review.save()
            messages.success(self.request, "Baho yangilandi.")
        else:
            # create
            try:
                Review.objects.create(
                    report=report,
                    reviewer=self.request.user,
                    score=form.cleaned_data["score"],
                    comment=form.cleaned_data.get("comment", ""),
                )
                messages.success(self.request, "Baho saqlandi.")
            except IntegrityError:
                # parallel submit bo‘lsa
                messages.warning(self.request, "Bu hisobot avval baholangan. Qayta urinib ko‘ring.")
        return redirect("reviews")  # baholar ro‘yxatiga qaytarish

from django.db.models import Q

from periods.models import Period
from directions.models import Direction
from accounts.models import User


class ReviewListView(LoginRequiredMixin, ListView):
    template_name = "reviews/review_list.html"
    context_object_name = "reviews"
    paginate_by = 10

    def dispatch(self, request, *args, **kwargs):
        if not (is_admin(request.user) or is_commission(request.user)):
            messages.error(request, "Baholar bo‘limi faqat komissiya, admin va superuser uchun.")
            return redirect("reports")
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        user = self.request.user
        qs = Review.objects.select_related(
            "reviewer", "report", "report__creator", "report__period", "report__direction"
        )

        if is_commission(user) and not is_admin(user):
            qs = qs.filter(reviewer=user)

        tutor = (self.request.GET.get("tutor") or "").strip()
        period_id = (self.request.GET.get("period") or "").strip()
        direction_id = (self.request.GET.get("direction") or "").strip()

        if tutor:
            qs = qs.filter(
                Q(report__creator__first_name__icontains=tutor) |
                Q(report__creator__last_name__icontains=tutor) |
                Q(report__creator__middle_name__icontains=tutor)
            )

        if period_id.isdigit():
            qs = qs.filter(report__period_id=int(period_id))

        if direction_id.isdigit():
            qs = qs.filter(report__direction_id=int(direction_id))

        return qs.order_by("-updated_at")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        ctx["periods"] = Period.objects.all().order_by("-created_at")
        ctx["directions"] = Direction.objects.all().order_by("short_name")

        ctx["tutor_val"] = (self.request.GET.get("tutor") or "").strip()
        ctx["period_val"] = (self.request.GET.get("period") or "").strip()
        ctx["direction_val"] = (self.request.GET.get("direction") or "").strip()

        qd = self.request.GET.copy()
        qd.pop("page", None)
        ctx["qs"] = qd.urlencode()

        return ctx

