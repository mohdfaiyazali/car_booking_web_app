from apps.notifications.tasks import send_booking_email


class NotificationService:
    @staticmethod
    def booking_created(booking):
        send_booking_email.delay(
            subject="Booking Created",
            message=f"Your booking #{booking.id} has been created.",
            recipient_list=[booking.customer.email],
        )
        send_booking_email.delay(
            subject="New Booking Alert",
            message=f"A new booking #{booking.id} was created for your car.",
            recipient_list=[booking.car.owner.email],
        )

    @staticmethod
    def booking_cancelled(booking):
        send_booking_email.delay(
            subject="Booking Cancelled",
            message=f"Your booking #{booking.id} has been cancelled.",
            recipient_list=[booking.customer.email],
        )
        send_booking_email.delay(
            subject="Booking Cancellation Alert",
            message=f"Booking #{booking.id} has been cancelled by customer.",
            recipient_list=[booking.car.owner.email],
        )

    @staticmethod
    def payment_success(booking):
        send_booking_email.delay(
            subject="Payment Confirmed",
            message=f"Payment received for booking #{booking.id}.",
            recipient_list=[booking.customer.email],
        )
