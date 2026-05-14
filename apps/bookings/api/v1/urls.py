from django.urls import path

from .views import (
    BookingApproveView,
    BookingCancelView,
    CheckAvailabilityView,
    BookingCompleteView,
    BookingCreateView,
    BookingRejectView,
    BookingStartView,
    MyBookingListView,
)

urlpatterns = [
    path("", BookingCreateView.as_view(), name="booking_create"),
    path("check-availability/", CheckAvailabilityView.as_view(), name="check_availability"),
    path("my/", MyBookingListView.as_view(), name="my_bookings"),
    path("<int:pk>/cancel/", BookingCancelView.as_view(), name="booking_cancel"),
    path("<int:pk>/approve/", BookingApproveView.as_view(), name="booking_approve"),
    path("<int:pk>/reject/", BookingRejectView.as_view(), name="booking_reject"),
    path("<int:pk>/start/", BookingStartView.as_view(), name="booking_start"),
    path("<int:pk>/complete/", BookingCompleteView.as_view(), name="booking_complete"),
]
