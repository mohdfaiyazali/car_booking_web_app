from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedModel


class Car(TimeStampedModel):
    class Status(models.TextChoices):
        AVAILABLE = "AVAILABLE", "Available"
        BOOKED = "BOOKED", "Booked"
        SERVICE = "SERVICE", "Under Service"
        UNAVAILABLE = "UNAVAILABLE", "Not Available"

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="owned_cars")
    brand = models.CharField(max_length=100)
    model = models.CharField(max_length=100)
    year = models.PositiveIntegerField()
    fuel_type = models.CharField(max_length=30)
    transmission = models.CharField(max_length=30)
    seating_capacity = models.PositiveSmallIntegerField()
    hourly_price = models.DecimalField(max_digits=10, decimal_places=2)
    price_24h = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.AVAILABLE)

    class Meta:
        indexes = [models.Index(fields=["brand", "model", "status", "fuel_type", "transmission"])]


class CarImage(TimeStampedModel):
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="cars/")
    is_primary = models.BooleanField(default=False)
