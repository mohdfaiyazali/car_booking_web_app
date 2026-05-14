from rest_framework import serializers

from apps.bookings.models import Booking
from apps.bookings.services import BookingService
from apps.cars.models import Car


class BookingSerializer(serializers.ModelSerializer):
    car_id = serializers.IntegerField(write_only=True)
    driver_id = serializers.IntegerField(write_only=True, required=False)
    coupon_code = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = Booking
        fields = (
            "id",
            "car_id",
            "car",
            "driver",
            "start_at",
            "end_at",
            "booking_type",
            "driver_id",
            "coupon_code",
            "status",
            "car_amount",
            "tax_amount",
            "discount_amount",
            "total_amount",
        )
        read_only_fields = ("status", "car_amount", "tax_amount", "discount_amount", "total_amount", "car", "driver")

    def create(self, validated_data):
        car_id = validated_data.pop("car_id")
        car = Car.objects.filter(pk=car_id).first()
        if not car:
            raise serializers.ValidationError({"car_id": "Invalid car id."})
        user = self.context["request"].user
        return BookingService.create_booking(customer=user, car=car, **validated_data)
