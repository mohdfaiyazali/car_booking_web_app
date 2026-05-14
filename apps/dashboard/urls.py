from django.urls import path

from apps.dashboard.views import DashboardTemplateView

urlpatterns = [
    path("", DashboardTemplateView.as_view(), name="dashboard_ui"),
]
