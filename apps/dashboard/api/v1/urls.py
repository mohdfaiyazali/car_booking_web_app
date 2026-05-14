from django.urls import path

from .views import DashboardSummaryView, DashboardTrendView

urlpatterns = [
    path("summary/", DashboardSummaryView.as_view(), name="dashboard_summary"),
    path("trends/", DashboardTrendView.as_view(), name="dashboard_trends"),
]
