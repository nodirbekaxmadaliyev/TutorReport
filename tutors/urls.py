from django.urls import path
from .views import (
    TutorListView, TutorCreateView, TutorDetailView, TutorUpdateView, TutorDeleteView
)

urlpatterns = [
    path("", TutorListView.as_view(), name="tutors"),
    path("create/", TutorCreateView.as_view(), name="tutor_create"),
    path("<int:pk>/", TutorDetailView.as_view(), name="tutor_detail"),
    path("<int:pk>/edit/", TutorUpdateView.as_view(), name="tutor_update"),
    path("<int:pk>/delete/", TutorDeleteView.as_view(), name="tutor_delete"),
]
