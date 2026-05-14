from datetime import timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.cars.models import Car
from apps.drivers.models import Driver, DriverAssignment
from apps.offers.models import Offer

User = get_user_model()


class BookingApiTests(APITestCase):
    def setUp(self):
        self.owner = User.objects.create_user(email="owner@example.com", password="OwnerPass123", role="MANAGER")
        self.customer = User.objects.create_user(email="cust@example.com", password="CustPass123", role="CUSTOMER")
        self.car = Car.objects.create(
            owner=self.owner,
            brand="Toyota",
            model="Innova",
            year=2022,
            fuel_type="Diesel",
            transmission="Automatic",
            seating_capacity=7,
            hourly_price="100.00",
            price_24h="2000.00",
        )
        self.offer = Offer.objects.create(
            code="SAVE10",
            title="Save 10%",
            discount_type="PERCENT",
            value="10.00",
            valid_from=timezone.now() - timedelta(days=1),
            valid_to=timezone.now() + timedelta(days=2),
            is_active=True,
        )
        self.similar_car = Car.objects.create(
            owner=self.owner,
            brand="Mahindra",
            model="XUV700",
            year=2023,
            fuel_type="Diesel",
            transmission="Automatic",
            seating_capacity=7,
            hourly_price="120.00",
            price_24h="2400.00",
        )
        self.driver = Driver.objects.create(
            owner=self.owner,
            name="Ajay",
            license_number="LIC-111",
            experience_years=4,
            status="AVAILABLE",
            hourly_charge="150.00",
        )
        DriverAssignment.objects.create(driver=self.driver, car=self.car, is_active=True)

    def _auth_as_customer(self):
        login_res = self.client.post(reverse("login"), {"email": "cust@example.com", "password": "CustPass123"}, format="json")
        token = login_res.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def _auth_as_manager(self):
        login_res = self.client.post(reverse("login"), {"email": "owner@example.com", "password": "OwnerPass123"}, format="json")
        token = login_res.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_create_booking_success(self):
        self._auth_as_customer()
        payload = {
            "car_id": self.car.id,
            "start_at": (timezone.now() + timedelta(hours=2)).isoformat(),
            "end_at": (timezone.now() + timedelta(hours=5)).isoformat(),
            "booking_type": "SELF",
        }
        res = self.client.post(reverse("booking_create"), payload, format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)

    def test_prevent_overlapping_booking(self):
        self._auth_as_customer()
        start = timezone.now() + timedelta(hours=2)
        end = timezone.now() + timedelta(hours=5)
        payload = {"car_id": self.car.id, "start_at": start.isoformat(), "end_at": end.isoformat(), "booking_type": "SELF"}
        self.client.post(reverse("booking_create"), payload, format="json")
        res = self.client.post(reverse("booking_create"), payload, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_create_booking_with_coupon(self):
        self._auth_as_customer()
        payload = {
            "car_id": self.car.id,
            "start_at": (timezone.now() + timedelta(hours=2)).isoformat(),
            "end_at": (timezone.now() + timedelta(hours=4)).isoformat(),
            "booking_type": "SELF",
            "coupon_code": "SAVE10",
        }
        res = self.client.post(reverse("booking_create"), payload, format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertGreater(float(res.data["discount_amount"]), 0.0)

    def test_cancel_booking(self):
        self._auth_as_customer()
        payload = {
            "car_id": self.car.id,
            "start_at": (timezone.now() + timedelta(hours=2)).isoformat(),
            "end_at": (timezone.now() + timedelta(hours=5)).isoformat(),
            "booking_type": "SELF",
        }
        create_res = self.client.post(reverse("booking_create"), payload, format="json")
        booking_id = create_res.data["id"]
        cancel_res = self.client.patch(reverse("booking_cancel", kwargs={"pk": booking_id}), {}, format="json")
        self.assertEqual(cancel_res.status_code, status.HTTP_200_OK)
        self.assertEqual(cancel_res.data["status"], "CANCELLED")

    def test_manager_booking_lifecycle(self):
        self._auth_as_customer()
        payload = {
            "car_id": self.car.id,
            "start_at": (timezone.now() + timedelta(hours=2)).isoformat(),
            "end_at": (timezone.now() + timedelta(hours=5)).isoformat(),
            "booking_type": "SELF",
        }
        create_res = self.client.post(reverse("booking_create"), payload, format="json")
        booking_id = create_res.data["id"]

        self._auth_as_manager()
        approve_res = self.client.patch(reverse("booking_approve", kwargs={"pk": booking_id}), {}, format="json")
        self.assertEqual(approve_res.status_code, status.HTTP_200_OK)
        self.assertEqual(approve_res.data["status"], "CONFIRMED")

        start_res = self.client.patch(reverse("booking_start", kwargs={"pk": booking_id}), {}, format="json")
        self.assertEqual(start_res.status_code, status.HTTP_200_OK)
        self.assertEqual(start_res.data["status"], "ONGOING")

        complete_res = self.client.patch(reverse("booking_complete", kwargs={"pk": booking_id}), {}, format="json")
        self.assertEqual(complete_res.status_code, status.HTTP_200_OK)
        self.assertEqual(complete_res.data["status"], "COMPLETED")

    def test_manager_cannot_do_invalid_transition(self):
        self._auth_as_customer()
        payload = {
            "car_id": self.car.id,
            "start_at": (timezone.now() + timedelta(hours=2)).isoformat(),
            "end_at": (timezone.now() + timedelta(hours=5)).isoformat(),
            "booking_type": "SELF",
        }
        create_res = self.client.post(reverse("booking_create"), payload, format="json")
        booking_id = create_res.data["id"]

        self._auth_as_manager()
        complete_res = self.client.patch(reverse("booking_complete", kwargs={"pk": booking_id}), {}, format="json")
        self.assertEqual(complete_res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_customer_cannot_approve_booking(self):
        self._auth_as_customer()
        payload = {
            "car_id": self.car.id,
            "start_at": (timezone.now() + timedelta(hours=2)).isoformat(),
            "end_at": (timezone.now() + timedelta(hours=5)).isoformat(),
            "booking_type": "SELF",
        }
        create_res = self.client.post(reverse("booking_create"), payload, format="json")
        booking_id = create_res.data["id"]
        approve_res = self.client.patch(reverse("booking_approve", kwargs={"pk": booking_id}), {}, format="json")
        self.assertEqual(approve_res.status_code, status.HTTP_403_FORBIDDEN)

    def test_check_availability_available(self):
        payload = {
            "car_id": self.car.id,
            "start_at": (timezone.now() + timedelta(hours=6)).isoformat(),
            "end_at": (timezone.now() + timedelta(hours=8)).isoformat(),
        }
        res = self.client.post(reverse("check_availability"), payload, format="json")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertTrue(res.data["available"])

    def test_check_availability_unavailable_with_suggestions(self):
        self._auth_as_customer()
        payload = {
            "car_id": self.car.id,
            "start_at": (timezone.now() + timedelta(hours=2)).isoformat(),
            "end_at": (timezone.now() + timedelta(hours=5)).isoformat(),
            "booking_type": "SELF",
        }
        self.client.post(reverse("booking_create"), payload, format="json")
        check_payload = {
            "car_id": self.car.id,
            "start_at": payload["start_at"],
            "end_at": payload["end_at"],
        }
        res = self.client.post(reverse("check_availability"), check_payload, format="json")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertFalse(res.data["available"])
        self.assertGreaterEqual(len(res.data["alternate_slots"]), 1)
        self.assertGreaterEqual(len(res.data["similar_cars"]), 1)

    def test_with_driver_booking_requires_driver_id(self):
        self._auth_as_customer()
        payload = {
            "car_id": self.car.id,
            "start_at": (timezone.now() + timedelta(hours=2)).isoformat(),
            "end_at": (timezone.now() + timedelta(hours=4)).isoformat(),
            "booking_type": "WITH_DRIVER",
        }
        res = self.client.post(reverse("booking_create"), payload, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_with_driver_booking_success(self):
        self._auth_as_customer()
        payload = {
            "car_id": self.car.id,
            "driver_id": self.driver.id,
            "start_at": (timezone.now() + timedelta(hours=2)).isoformat(),
            "end_at": (timezone.now() + timedelta(hours=4)).isoformat(),
            "booking_type": "WITH_DRIVER",
        }
        res = self.client.post(reverse("booking_create"), payload, format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertIsNotNone(res.data["driver"])
