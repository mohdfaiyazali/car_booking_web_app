from rest_framework import serializers

from apps.bookings.models import Booking
from apps.payments.models import Payment
from apps.payments.services import PaymentService


class PaymentSerializer(serializers.ModelSerializer):
    booking_id = serializers.IntegerField(write_only=True)

    class Meta:
        model = Payment
        fields = (
            "id",
            "booking_id",
            "booking",
            "gateway",
            "status",
            "amount",
            "currency",
            "gateway_order_id",
            "gateway_payment_id",
            "idempotency_key",
        )
        read_only_fields = ("status", "amount", "currency", "gateway_order_id", "gateway_payment_id", "idempotency_key", "booking")

    def create(self, validated_data):
        booking_id = validated_data.pop("booking_id")
        booking = Booking.objects.filter(pk=booking_id).first()
        if not booking:
            raise serializers.ValidationError({"booking_id": "Invalid booking id."})
        return PaymentService.create_payment(booking=booking, **validated_data)


class PaymentWebhookSerializer(serializers.Serializer):
    payment_id = serializers.IntegerField()
    event = serializers.ChoiceField(choices=["payment.success", "payment.failed"])
    gateway_payment_id = serializers.CharField(required=False, allow_blank=True)
