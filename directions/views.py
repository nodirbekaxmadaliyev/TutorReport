from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import ListView, CreateView, DetailView, UpdateView

from .models import Direction


class AdminOrSuperuserRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        u = self.request.user
        return u.is_authenticated and (u.is_superuser or getattr(u, "role", None) == "admin")


class DirectionListView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, ListView):
    model = Direction
    template_name = "directions/direction_list.html"
    context_object_name = "directions"
    paginate_by = 20

    def get_queryset(self):
        qs = Direction.objects.all().order_by("-created_at")

        q = self.request.GET.get("q", "").strip()
        if q:
            qs = qs.filter(Q(short_name__icontains=q) | Q(tasks__icontains=q))

        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["stats_total"] = Direction.objects.count()
        ctx["q_val"] = self.request.GET.get("q", "").strip()
        return ctx


class DirectionCreateView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, CreateView):
    model = Direction
    template_name = "directions/direction_form.html"
    success_url = reverse_lazy("directions")
    fields = ("short_name", "full_name", "tasks")

    def form_valid(self, form):
        messages.success(self.request, "Yo‘nalish muvaffaqiyatli yaratildi.")
        return super().form_valid(form)


class DirectionDetailView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, DetailView):
    model = Direction
    template_name = "directions/direction_detail.html"
    context_object_name = "direction"


class DirectionUpdateView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, UpdateView):
    model = Direction
    template_name = "directions/direction_form.html"
    fields = ("short_name", "full_name", "tasks")

    def form_valid(self, form):
        messages.success(self.request, "Yo‘nalish muvaffaqiyatli tahrirlandi.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse("direction_detail", kwargs={"pk": self.object.pk})


class DirectionDeleteView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, View):
    """
    Modal'dagi 'Ha' bosilganda POST keladi.
    Agar yo‘nalishga bog‘langan hisobot(lar) bo‘lsa -> o‘chirmaydi.
    """
    def post(self, request, pk):
        direction = get_object_or_404(Direction, pk=pk)

        # 1) related_name="reports" bo'lsa (tavsiya)
        reports_qs = getattr(direction, "reports", None)
        if reports_qs is not None and hasattr(reports_qs, "exists"):
            has_reports = reports_qs.exists()
        else:
            # 2) default reverse: report_set
            try:
                has_reports = direction.report_set.exists()
            except Exception:
                has_reports = False

        if has_reports:
            messages.error(request, "Bu yo‘nalishga bog‘langan hisobotlar bor. O‘chirish mumkin emas.")
            return redirect("direction_detail", pk=direction.pk)

        direction.delete()
        messages.success(request, "Yo‘nalish o‘chirildi.")
        return redirect("directions")
