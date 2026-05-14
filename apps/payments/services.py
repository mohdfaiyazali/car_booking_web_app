from uuid import uuid4

from rest_framework.exceptions import ValidationError

from apps.bookings.models import Booking
from apps.notifications.services import NotificationService
from apps.payments.models import Payment, PaymentTransaction


class PaymentService:
    @staticmethod
    def create_payment(*, booking, gateway):
        if booking.status == Booking.Status.CANCELLED:
            raise ValidationError("Cannot create payment for cancelled booking.")
        if hasattr(booking, "payment"):
            raise ValidationError("Payment already exists for this booking.")
        return Payment.objects.create(
            booking=booking,
            gateway=gateway,
            amount=booking.total_amount,
            currency="INR",
            gateway_order_id=f"order_{uuid4().hex[:16]}",
            idempotency_key=uuid4().hex,
        )

    @staticmethod
    def handle_webhook(*, payment, event, payload):
        PaymentTransaction.objects.create(payment=payment, event=event, payload=payload)
        if event == "payment.success":
            payment.status = Payment.Status.SUCCESS
            payment.gateway_payment_id = payload.get("gateway_payment_id", payment.gateway_payment_id)
            payment.save(update_fields=["status", "gateway_payment_id", "updated_at"])
            if payment.booking.status == Booking.Status.PENDING:
                payment.booking.status = Booking.Status.CONFIRMED
                payment.booking.save(update_fields=["status", "updated_at"])
            NotificationService.payment_success(payment.booking)
        elif event == "payment.failed":
            payment.status = Payment.Status.FAILED
            payment.save(update_fields=["status", "updated_at"])
        return payment
