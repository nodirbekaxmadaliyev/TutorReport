from django.urls import path
from .views import ReviewListView, ReviewUpsertView

urlpatterns = [
    path("", ReviewListView.as_view(), name="reviews"),
    path("report/<int:report_id>/", ReviewUpsertView.as_view(), name="review_upsert"),
]
