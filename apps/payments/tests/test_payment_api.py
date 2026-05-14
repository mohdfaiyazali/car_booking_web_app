from datetime import timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.bookings.models import Booking
from apps.cars.models import Car

User = get_user_model()


class PaymentApiTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(email="owner2@example.com", password="OwnerPass123", role="MANAGER")
        self.customer = User.objects.create_user(email="cust2@example.com", password="CustPass123", role="CUSTOMER")
        self.car = Car.objects.create(
            owner=self.owner,
            brand="Honda",
            model="City",
            year=2021,
            fuel_type="Petrol",
            transmission="Manual",
            seating_capacity=5,
            hourly_price="90.00",
            price_24h="1800.00",
        )
        self.booking = Booking.objects.create(
            customer=self.customer,
            car=self.car,
            start_at=timezone.now() + timedelta(hours=4),
            end_at=timezone.now() + timedelta(hours=8),
            booking_type="SELF",
            status="PENDING",
            car_amount="360.00",
            tax_amount="64.80",
            total_amount="424.80",
        )

    def _auth_as_customer(self):
        login_res = self.client.post(reverse("login"), {"email": "cust2@example.com", "password": "CustPass123"}, format="json")
        token = login_res.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_create_payment(self):
        self._auth_as_customer()
        res = self.client.post(
            reverse("payment_create"),
            {"booking_id": self.booking.id, "gateway": "RAZORPAY"},
            format="json",
        )
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertEqual(res.data["status"], "PENDING")

    def test_webhook_success_confirms_booking(self):
        self._auth_as_customer()
        create_res = self.client.post(
            reverse("payment_create"),
            {"booking_id": self.booking.id, "gateway": "RAZORPAY"},
            format="json",
        )
        payment_id = create_res.data["id"]
        webhook_res = self.client.post(
            reverse("payment_webhook"),
            {"payment_id": payment_id, "event": "payment.success", "gateway_payment_id": "pay_123"},
            format="json",
        )
        self.assertEqual(webhook_res.status_code, status.HTTP_200_OK)
        self.assertEqual(webhook_res.data["status"], "SUCCESS")
        self.booking.refresh_from_db()
        self.assertEqual(self.booking.status, "CONFIRMED")
