from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DetailView
from django.contrib import messages
from .forms import PeriodForm
from django.shortcuts import redirect, get_object_or_404
from django.views import View
from django.urls import reverse

from .models import Period

class AdminOrSuperuserRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        u = self.request.user
        return u.is_authenticated and (u.is_superuser or getattr(u, "role", None) == "admin")

class PeriodListView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, ListView):
    model = Period
    template_name = "periods/period_list.html"
    context_object_name = "periods"
    paginate_by = 20  # xohlasangiz o'zgartiring

    def get_queryset(self):
        qs = Period.objects.all().order_by("-created_at")

        q = self.request.GET.get("q", "").strip()
        date_in = self.request.GET.get("date", "").strip()     # yyyy-mm-dd
        status = self.request.GET.get("status", "all").strip() # all|active|inactive

        if q:
            qs = qs.filter(title__icontains=q)

        if date_in:
            # DateField formatiga mos bo'lsa ishlaydi: 'YYYY-MM-DD'
            qs = qs.filter(start_date__lte=date_in, end_date__gte=date_in)

        if status == "active":
            qs = qs.filter(is_active=True)
        elif status == "inactive":
            qs = qs.filter(is_active=False)

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)

        # Statistika
        total = Period.objects.count()
        active = Period.objects.filter(is_active=True).count()

        ctx["stats_total"] = total
        ctx["stats_active"] = active

        # Form qiymatlarini qayta chiqarish uchun
        ctx["q_val"] = self.request.GET.get("q", "").strip()
        ctx["date_val"] = self.request.GET.get("date", "").strip()
        ctx["status_val"] = self.request.GET.get("status", "all").strip()

        return ctx

class PeriodCreateView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, CreateView):
    model = Period
    template_name = "periods/period_form.html"
    success_url = reverse_lazy("periods")
    form_class = PeriodForm

    # creator va created_at formda ko‘rinmaydi

    def form_valid(self, form):
        form.instance.creator = self.request.user  # ✅ avtomatik bog‘lash
        messages.success(self.request, "Chorak muvaffaqiyatli yaratildi.")
        return super().form_valid(form)

class PeriodDetailView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, DetailView):
    model = Period
    template_name = "periods/period_detail.html"
    context_object_name = "period"

class PeriodDeleteView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, View):
    """
    Faqat POST orqali o'chirish.
    Agar periodga bog'langan hisobot bo'lsa -> o'chirmaydi.
    """
    def post(self, request, pk):
        period = get_object_or_404(Period, pk=pk)

        # 1) related_name="reports" bo'lsa
        reports_qs = getattr(period, "reports", None)
        if reports_qs is not None and hasattr(reports_qs, "exists"):
            has_reports = reports_qs.exists()
        else:
            # 2) default reverse relation: report_set
            try:
                has_reports = period.report_set.exists()
            except Exception:
                # Agar hali Report modeli yo'q bo'lsa yoki relation yo'q bo'lsa
                has_reports = False

        if has_reports:
            messages.error(request, "Bu chorakka bog‘langan hisobotlar bor. O‘chirish mumkin emas.")
            return redirect("period_detail", pk=period.pk)

        period.delete()
        messages.success(request, "Chorak o‘chirildi.")
        return redirect("periods")

class PeriodUpdateView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, UpdateView):
    model = Period
    form_class = PeriodForm
    template_name = "periods/period_form.html"  # ✅ create bilan bir template ishlatamiz

    def form_valid(self, form):
        messages.success(self.request, "Chorak muvaffaqiyatli tahrirlandi.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("period_detail", kwargs={"pk": self.object.pk})