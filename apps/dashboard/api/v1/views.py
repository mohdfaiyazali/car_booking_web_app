from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db.models import Count, Sum
from django.db.models.functions import TruncDate
from django.utils import timezone
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.bookings.models import Booking
from apps.core.permissions import IsManagerOrAdmin

User = get_user_model()


class DashboardSummaryView(APIView):
    permission_classes = [IsManagerOrAdmin]

    def get(self, request):
        owner_filter = {}
        if request.user.role == "MANAGER":
            owner_filter["car__owner"] = request.user

        completed_statuses = [Booking.Status.CONFIRMED, Booking.Status.ONGOING, Booking.Status.COMPLETED]
        booking_qs = Booking.objects.filter(**owner_filter)
        total_bookings = booking_qs.count()
        revenue = booking_qs.filter(status__in=completed_statuses).aggregate(total=Sum("total_amount"))["total"] or 0

        most_booked = (
            booking_qs.values("car_id", "car__brand", "car__model")
            .annotate(total=Count("id"))
            .order_by("-total")[:5]
        )

        active_users = (
            User.objects.filter(bookings__in=booking_qs)
            .distinct()
            .count()
        )

        return Response(
            {
                "total_bookings": total_bookings,
                "revenue": revenue,
                "most_booked_cars": list(most_booked),
                "active_users": active_users,
            }
        )


class DashboardTrendView(APIView):
    permission_classes = [IsManagerOrAdmin]

    def get(self, request):
        days = int(request.query_params.get("days", 7))
        start = timezone.now() - timedelta(days=days)

        owner_filter = {}
        if request.user.role == "MANAGER":
            owner_filter["car__owner"] = request.user

        trend = (
            Booking.objects.filter(created_at__gte=start, **owner_filter)
            .annotate(day=TruncDate("created_at"))
            .values("day")
            .annotate(count=Count("id"), revenue=Sum("total_amount"))
            .order_by("day")
        )
        return Response({"days": days, "trend": list(trend)})
