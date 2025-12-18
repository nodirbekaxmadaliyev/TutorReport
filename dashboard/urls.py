from django.urls import path
from .views import DashboardView
# Create your views here.
urlpatterns = [
    path('', DashboardView.as_view(), name = 'dashboard'),
]