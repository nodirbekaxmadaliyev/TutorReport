from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import ListView, CreateView, DetailView, UpdateView

from .forms import TutorForm

User = get_user_model()


class AdminOrSuperuserRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        u = self.request.user
        return u.is_authenticated and (u.is_superuser or getattr(u, "role", None) == "admin")


class TutorListView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, ListView):
    template_name = "tutors/tutor_list.html"
    context_object_name = "tutors"
    paginate_by = 20

    def get_queryset(self):
        qs = User.objects.filter(role=User.Role.TUTOR).order_by("-date_joined")

        q = (self.request.GET.get("q") or "").strip()
        if q:
            qs = qs.filter(
                Q(first_name__icontains=q) |
                Q(last_name__icontains=q) |
                Q(middle_name__icontains=q) |
                Q(phone__icontains=q) |
                Q(username__icontains=q)
            )
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["stats_total"] = User.objects.filter(role=User.Role.TUTOR).count()
        ctx["q_val"] = (self.request.GET.get("q") or "").strip()
        return ctx


class TutorCreateView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, CreateView):
    model = User
    form_class = TutorForm
    template_name = "tutors/tutor_form.html"
    success_url = reverse_lazy("tutors")

    def form_valid(self, form):
        obj = form.save(commit=False)
        obj.role = User.Role.TUTOR          # ✅ tutor avtomatik
        obj.username = ""                   # ✅ model save() ichida ism.fam.id generatsiya qiladi
        obj.is_active = True
        obj.save()
        messages.success(self.request, "Tutor muvaffaqiyatli yaratildi.")
        return redirect("tutor_detail", pk=obj.pk)


class TutorDetailView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, DetailView):
    model = User
    template_name = "tutors/tutor_detail.html"
    context_object_name = "tutor"

    def get_queryset(self):
        return User.objects.filter(role=User.Role.TUTOR)


class TutorUpdateView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, UpdateView):
    model = User
    form_class = TutorForm
    template_name = "tutors/tutor_form.html"

    def get_queryset(self):
        return User.objects.filter(role=User.Role.TUTOR)

    def form_valid(self, form):
        obj = form.save(commit=False)
        obj.role = User.Role.TUTOR  # ✅ update qilsa ham role tutor bo‘lib qoladi
        obj.save()
        messages.success(self.request, "Tutor ma’lumotlari yangilandi.")
        return redirect("tutor_detail", pk=obj.pk)


class TutorDeleteView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, View):
    """
    Modal'dagi 'Ha' bosilganda POST keladi.
    Agar tutorga bog'langan hisobot bo'lsa o'chirmasin (agar sizda relation bo'lsa).
    """
    def post(self, request, pk):
        tutor = get_object_or_404(User, pk=pk, role=User.Role.TUTOR)

        # Ixtiyoriy: bog'langan hisobot tekshiruvi (Report modeli bo'lsa)
        # - agar Report.user FK bo'lsa (related_name="reports") => tutor.reports.exists()
        # - yoki default => tutor.report_set.exists()
        reports_qs = getattr(tutor, "reports", None)
        if reports_qs is not None and hasattr(reports_qs, "exists"):
            has_reports = reports_qs.exists()
        else:
            try:
                has_reports = tutor.report_set.exists()
            except Exception:
                has_reports = False

        if has_reports:
            messages.error(request, "Bu tutorga bog‘langan hisobotlar bor. O‘chirish mumkin emas.")
            return redirect("tutor_detail", pk=tutor.pk)

        tutor.delete()  # ✅ sizning delete() rasmni ham o'chiradi
        messages.success(request, "Tutor o‘chirildi.")
        return redirect("tutors")
