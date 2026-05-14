from datetime import timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.bookings.models import Booking
from apps.cars.models import Car

User = get_user_model()


class ReviewFavoriteApiTests(APITestCase):
    def setUp(self):
        self.manager = User.objects.create_user(email="revmgr@example.com", password="MgrPass123", role="MANAGER")
        self.customer = User.objects.create_user(email="revcust@example.com", password="CustPass123", role="CUSTOMER")
        self.car = Car.objects.create(
            owner=self.manager,
            brand="Skoda",
            model="Slavia",
            year=2024,
            fuel_type="Petrol",
            transmission="Manual",
            seating_capacity=5,
            hourly_price="110.00",
            price_24h="2100.00",
        )
        self.booking_completed = Booking.objects.create(
            customer=self.customer,
            car=self.car,
            start_at=timezone.now() - timedelta(days=2),
            end_at=timezone.now() - timedelta(days=1, hours=20),
            booking_type="SELF",
            status="COMPLETED",
            total_amount="250.00",
        )
        self.booking_pending = Booking.objects.create(
            customer=self.customer,
            car=self.car,
            start_at=timezone.now() + timedelta(days=1),
            end_at=timezone.now() + timedelta(days=1, hours=3),
            booking_type="SELF",
            status="PENDING",
            total_amount="300.00",
        )

    def _auth_customer(self):
        login_res = self.client.post(reverse("login"), {"email": "revcust@example.com", "password": "CustPass123"}, format="json")
        token = login_res.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_review_allowed_for_completed_booking(self):
        self._auth_customer()
        payload = {"booking_id": self.booking_completed.id, "rating": 5, "comment": "Very good"}
        res = self.client.post(reverse("review_create"), payload, format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)

    def test_review_not_allowed_for_non_completed_booking(self):
        self._auth_customer()
        payload = {"booking_id": self.booking_pending.id, "rating": 4, "comment": "Good"}
        res = self.client.post(reverse("review_create"), payload, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_favorite_create_and_delete(self):
        self._auth_customer()
        create_res = self.client.post(reverse("favorite_list_create"), {"car": self.car.id}, format="json")
        self.assertEqual(create_res.status_code, status.HTTP_201_CREATED)
        favorite_id = create_res.data["id"]
        list_res = self.client.get(reverse("favorite_list_create"))
        self.assertEqual(list_res.status_code, status.HTTP_200_OK)
        self.assertEqual(len(list_res.data["results"]), 1)
        delete_res = self.client.delete(reverse("favorite_delete", kwargs={"pk": favorite_id}))
        self.assertEqual(delete_res.status_code, status.HTTP_204_NO_CONTENT)
