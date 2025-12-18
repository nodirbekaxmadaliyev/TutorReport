from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse, reverse_lazy
from django.views import View
from django.views.generic import ListView, CreateView, DetailView, UpdateView

from .forms import CommissionForm

User = get_user_model()


class AdminOrSuperuserRequiredMixin(UserPassesTestMixin):
    def test_func(self):
        u = self.request.user
        return u.is_authenticated and (u.is_superuser or getattr(u, "role", None) == "admin")


class CommissionListView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, ListView):
    template_name = "commissions/commission_list.html"
    context_object_name = "members"
    paginate_by = 20

    def get_queryset(self):
        qs = User.objects.filter(role=User.Role.COMMISSION).order_by("-date_joined")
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
        ctx["stats_total"] = User.objects.filter(role=User.Role.COMMISSION).count()
        ctx["q_val"] = (self.request.GET.get("q") or "").strip()
        return ctx


class CommissionCreateView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, CreateView):
    model = User
    form_class = CommissionForm
    template_name = "commissions/commission_form.html"
    success_url = reverse_lazy("commissions")

    def form_valid(self, form):
        obj = form.save(commit=False)
        obj.role = User.Role.COMMISSION   # ✅ komissiya avtomatik
        obj.username = ""                 # ✅ model save() ichida generatsiya qiladi
        obj.is_active = True
        obj.save()
        messages.success(self.request, "Komissiya a’zosi muvaffaqiyatli yaratildi.")
        return redirect("commission_detail", pk=obj.pk)


class CommissionDetailView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, DetailView):
    model = User
    template_name = "commissions/commission_detail.html"
    context_object_name = "member"

    def get_queryset(self):
        return User.objects.filter(role=User.Role.COMMISSION)


class CommissionUpdateView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, UpdateView):
    model = User
    form_class = CommissionForm
    template_name = "commissions/commission_form.html"

    def get_queryset(self):
        return User.objects.filter(role=User.Role.COMMISSION)

    def form_valid(self, form):
        obj = form.save(commit=False)
        obj.role = User.Role.COMMISSION  # ✅ update qilsa ham komissiya bo‘lib qoladi
        obj.save()
        messages.success(self.request, "Komissiya a’zosi ma’lumotlari yangilandi.")
        return redirect("commission_detail", pk=obj.pk)


class CommissionDeleteView(LoginRequiredMixin, AdminOrSuperuserRequiredMixin, View):
    def post(self, request, pk):
        member = get_object_or_404(User, pk=pk, role=User.Role.COMMISSION)

        # Ixtiyoriy: bog'langan baholar / reviewlar bo'lsa o'chirmaslik (keyin model kelganda moslaymiz)
        member.delete()  # ✅ rasm ham o'chadi
        messages.success(request, "Komissiya a’zosi o‘chirildi.")
        return redirect("commissions")
