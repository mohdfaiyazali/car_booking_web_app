from django.urls import path

from .views import DriverAssignmentCreateView, DriverListCreateView

urlpatterns = [
    path("", DriverListCreateView.as_view(), name="driver_list_create"),
    path("assignments/", DriverAssignmentCreateView.as_view(), name="driver_assignment_create"),
]
