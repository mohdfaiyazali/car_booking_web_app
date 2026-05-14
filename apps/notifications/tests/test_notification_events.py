from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from apps.bookings.models import Booking
from apps.bookings.services import BookingService
from apps.cars.models import Car
from apps.payments.models import Payment
from apps.payments.services import PaymentService

User = get_user_model()


class NotificationEventTests(TestCase):
    def setUp(self):
        self.manager = User.objects.create_user(email="nmgr@example.com", password="MgrPass123", role="MANAGER")
        self.customer = User.objects.create_user(email="ncust@example.com", password="CustPass123", role="CUSTOMER")
        self.car = Car.objects.create(
            owner=self.manager,
            brand="Kia",
            model="Seltos",
            year=2023,
            fuel_type="Petrol",
            transmission="Automatic",
            seating_capacity=5,
            hourly_price="100.00",
            price_24h="2000.00",
        )

    @patch("apps.notifications.services.send_booking_email.delay")
    def test_booking_create_dispatches_notifications(self, mocked_delay):
        BookingService.create_booking(
            customer=self.customer,
            car=self.car,
            start_at=timezone.now() + timedelta(hours=2),
            end_at=timezone.now() + timedelta(hours=4),
            booking_type=Booking.BookingType.SELF,
        )
        self.assertEqual(mocked_delay.call_count, 2)

    @patch("apps.notifications.services.send_booking_email.delay")
    def test_booking_cancel_dispatches_notifications(self, mocked_delay):
        booking = BookingService.create_booking(
            customer=self.customer,
            car=self.car,
            start_at=timezone.now() + timedelta(hours=3),
            end_at=timezone.now() + timedelta(hours=5),
            booking_type=Booking.BookingType.SELF,
        )
        mocked_delay.reset_mock()
        BookingService.cancel_booking(booking=booking, user=self.customer)
        self.assertEqual(mocked_delay.call_count, 2)

    @patch("apps.notifications.services.send_booking_email.delay")
    def test_payment_success_dispatches_customer_notification(self, mocked_delay):
        booking = BookingService.create_booking(
            customer=self.customer,
            car=self.car,
            start_at=timezone.now() + timedelta(hours=6),
            end_at=timezone.now() + timedelta(hours=8),
            booking_type=Booking.BookingType.SELF,
        )
        mocked_delay.reset_mock()
        payment = PaymentService.create_payment(booking=booking, gateway=Payment.Gateway.RAZORPAY)
        PaymentService.handle_webhook(
            payment=payment,
            event="payment.success",
            payload={"gateway_payment_id": "pay_abc"},
        )
        self.assertEqual(mocked_delay.call_count, 1)
