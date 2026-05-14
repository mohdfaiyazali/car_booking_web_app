from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

User = get_user_model()


class DriverApiTests(APITestCase):
    def setUp(self):
        self.manager = User.objects.create_user(email="mgr@example.com", password="MgrPass123", role="MANAGER")

    def test_manager_can_create_driver(self):
        login_res = self.client.post(reverse("login"), {"email": "mgr@example.com", "password": "MgrPass123"}, format="json")
        token = login_res.data["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {token}")
        payload = {
            "name": "Ravi Kumar",
            "license_number": "DL123456",
            "experience_years": 5,
            "status": "AVAILABLE",
            "hourly_charge": "200.00",
        }
        res = self.client.post(reverse("driver_list_create"), payload, format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
