from django.urls import path
from .views import (
    DirectionListView, DirectionCreateView, DirectionDetailView,
    DirectionUpdateView, DirectionDeleteView
)

urlpatterns = [
    path("", DirectionListView.as_view(), name="directions"),
    path("create/", DirectionCreateView.as_view(), name="direction_create"),
    path("<int:pk>/", DirectionDetailView.as_view(), name="direction_detail"),
    path("<int:pk>/edit/", DirectionUpdateView.as_view(), name="direction_update"),
    path("<int:pk>/delete/", DirectionDeleteView.as_view(), name="direction_delete"),
]
