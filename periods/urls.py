from django.urls import path
from .views import PeriodListView, PeriodCreateView, PeriodDetailView, PeriodDeleteView, PeriodUpdateView

urlpatterns = [
    path("", PeriodListView.as_view(), name="periods"),
    path("create/", PeriodCreateView.as_view(), name="period_create"),
    path("<int:pk>/", PeriodDetailView.as_view(), name="period_detail"),
    path("<int:pk>/delete/", PeriodDeleteView.as_view(), name="period_delete"),
    path("<int:pk>/edit/", PeriodUpdateView.as_view(), name="period_update"),
]
