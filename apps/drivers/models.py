from django.conf import settings
from django.db import models

from apps.cars.models import Car
from apps.core.models import TimeStampedModel


class Driver(TimeStampedModel):
    class Status(models.TextChoices):
        AVAILABLE = "AVAILABLE", "Available"
        ON_TRIP = "ON_TRIP", "On Trip"
        OFF_DUTY = "OFF_DUTY", "Off Duty"

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="drivers")
    name = models.CharField(max_length=150)
    license_number = models.CharField(max_length=80, unique=True)
    experience_years = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.AVAILABLE)
    hourly_charge = models.DecimalField(max_digits=10, decimal_places=2, default=0)


class DriverAssignment(TimeStampedModel):
    driver = models.OneToOneField(Driver, on_delete=models.CASCADE, related_name="assignment")
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name="driver_assignments")
    is_active = models.BooleanField(default=True)
