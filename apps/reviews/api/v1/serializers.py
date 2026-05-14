from rest_framework import serializers

from apps.bookings.models import Booking
from apps.reviews.models import Favorite, Review


class ReviewSerializer(serializers.ModelSerializer):
    booking_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Review
        fields = ("id", "booking_id", "booking", "car", "user", "rating", "comment", "created_at")
        read_only_fields = ("booking", "car", "user", "created_at")

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value

    def create(self, validated_data):
        booking_id = validated_data.pop("booking_id")
        user = self.context["request"].user
        booking = Booking.objects.select_related("car").filter(pk=booking_id, customer=user).first()
        if not booking:
            raise serializers.ValidationError({"booking_id": "Invalid booking for this user."})
        if booking.status != Booking.Status.COMPLETED:
            raise serializers.ValidationError({"booking_id": "Review allowed only after completed booking."})
        if hasattr(booking, "review"):
            raise serializers.ValidationError({"booking_id": "Review already submitted for this booking."})
        return Review.objects.create(booking=booking, car=booking.car, user=user, **validated_data)


class FavoriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Favorite
        fields = ("id", "user", "car", "created_at")
        read_only_fields = ("user", "created_at")
