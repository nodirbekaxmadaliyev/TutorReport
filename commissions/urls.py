from django.urls import path
from .views import (
    CommissionListView, CommissionCreateView, CommissionDetailView,
    CommissionUpdateView, CommissionDeleteView
)

urlpatterns = [
    path("", CommissionListView.as_view(), name="commissions"),
    path("create/", CommissionCreateView.as_view(), name="commission_create"),
    path("<int:pk>/", CommissionDetailView.as_view(), name="commission_detail"),
    path("<int:pk>/edit/", CommissionUpdateView.as_view(), name="commission_update"),
    path("<int:pk>/delete/", CommissionDeleteView.as_view(), name="commission_delete"),
]
