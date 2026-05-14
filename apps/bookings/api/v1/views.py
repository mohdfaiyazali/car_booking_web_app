from rest_framework import generics, status
from rest_framework.response import Response

from apps.bookings.availability import AvailabilityService
from apps.bookings.models import Booking
from apps.bookings.services import BookingService
from apps.cars.api.v1.serializers import CarSerializer
from apps.cars.models import Car
from apps.core.permissions import IsCustomer, IsManagerOrAdmin
from .availability_serializers import AvailabilityCheckSerializer
from .serializers import BookingSerializer


class BookingCreateView(generics.CreateAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsCustomer]


class MyBookingListView(generics.ListAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsCustomer]

    def get_queryset(self):
        return Booking.objects.select_related("car").filter(customer=self.request.user).order_by("-created_at")


class BookingCancelView(generics.GenericAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsCustomer]

    def patch(self, request, pk):
        booking = Booking.objects.filter(pk=pk).first()
        if not booking:
            return Response({"detail": "Booking not found."}, status=status.HTTP_404_NOT_FOUND)
        booking = BookingService.cancel_booking(booking=booking, user=request.user)
        return Response(BookingSerializer(booking).data, status=status.HTTP_200_OK)


class BookingManagerStatusUpdateView(generics.GenericAPIView):
    serializer_class = BookingSerializer
    permission_classes = [IsManagerOrAdmin]
    target_status = None

    def patch(self, request, pk):
        booking = Booking.objects.select_related("car").filter(pk=pk).first()
        if not booking:
            return Response({"detail": "Booking not found."}, status=status.HTTP_404_NOT_FOUND)
        booking = BookingService.manager_update_status(
            booking=booking,
            manager=request.user,
            target_status=self.target_status,
        )
        return Response(BookingSerializer(booking).data, status=status.HTTP_200_OK)


class BookingApproveView(BookingManagerStatusUpdateView):
    target_status = Booking.Status.CONFIRMED


class BookingStartView(BookingManagerStatusUpdateView):
    target_status = Booking.Status.ONGOING


class BookingCompleteView(BookingManagerStatusUpdateView):
    target_status = Booking.Status.COMPLETED


class BookingRejectView(BookingManagerStatusUpdateView):
    target_status = Booking.Status.CANCELLED


class CheckAvailabilityView(generics.GenericAPIView):
    permission_classes = []
    serializer_class = AvailabilityCheckSerializer

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        car = Car.objects.filter(pk=serializer.validated_data["car_id"]).first()
        if not car:
            return Response({"detail": "Car not found."}, status=status.HTTP_404_NOT_FOUND)

        start_at = serializer.validated_data["start_at"]
        end_at = serializer.validated_data["end_at"]
        available = AvailabilityService.is_available(car=car, start_at=start_at, end_at=end_at)

        if available:
            return Response({"available": True, "alternate_slots": [], "similar_cars": []}, status=status.HTTP_200_OK)

        slots = AvailabilityService.suggest_alternate_slots(car=car, start_at=start_at, end_at=end_at)
        cars = AvailabilityService.suggest_similar_cars(car=car, start_at=start_at, end_at=end_at)
        return Response(
            {
                "available": False,
                "alternate_slots": slots,
                "similar_cars": CarSerializer(cars, many=True).data,
            },
            status=status.HTTP_200_OK,
        )
