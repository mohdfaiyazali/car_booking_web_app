from datetime import timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.bookings.models import Booking
from apps.cars.models import Car

User = get_user_model()


class DashboardApiTests(APITestCase):
    def setUp(self):
        self.manager = User.objects.create_user(email="dashmgr@example.com", password="MgrPass123", role="MANAGER")
        self.customer = User.objects.create_user(email="dashcust@example.com", password="CustPass123", role="CUSTOMER")
        self.car = Car.objects.create(
            owner=self.manager,
            brand="Toyota",
            model="Camry",
            year=2020,
            fuel_type="Petrol",
            transmission="Automatic",
            seating_capacity=5,
            hourly_price="120.00",
            price_24h="2200.00",
        )
        Booking.objects.create(
            customer=self.customer,
            car=self.car,
            start_at=timezone.now() + timedelta(hours=5),
            end_at=timezone.now() + timedelta(hours=7),
            booking_type="SELF",
            status="CONFIRMED",
            total_amount="300.00",
        )

    def _auth(self, email, password):
        login_res = self.client.post(reverse("login"), {"email": email, "password": password}, format="json")
        token = login_res.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_manager_can_view_dashboard_summary(self):
        self._auth("dashmgr@example.com", "MgrPass123")
        res = self.client.get(reverse("dashboard_summary"))
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["total_bookings"], 1)
        self.assertGreaterEqual(float(res.data["revenue"]), 300.0)

    def test_customer_cannot_view_dashboard(self):
        self._auth("dashcust@example.com", "CustPass123")
        res = self.client.get(reverse("dashboard_summary"))
        self.assertEqual(res.status_code, status.HTTP_403_FORBIDDEN)

    def test_manager_can_view_dashboard_trends(self):
        self._auth("dashmgr@example.com", "MgrPass123")
        res = self.client.get(reverse("dashboard_trends"))
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn("trend", res.data)
