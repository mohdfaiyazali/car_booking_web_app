from django.conf import settings
from django.db import models

from apps.cars.models import Car
from apps.core.models import TimeStampedModel
from apps.drivers.models import Driver
from apps.offers.models import Offer


class Booking(TimeStampedModel):
    class BookingType(models.TextChoices):
        SELF = "SELF", "Self Drive"
        WITH_DRIVER = "WITH_DRIVER", "With Driver"

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        CONFIRMED = "CONFIRMED", "Confirmed"
        ONGOING = "ONGOING", "Ongoing"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    customer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="bookings")
    car = models.ForeignKey(Car, on_delete=models.CASCADE, related_name="bookings")
    driver = models.ForeignKey(Driver, on_delete=models.SET_NULL, null=True, blank=True, related_name="bookings")
    offer = models.ForeignKey(Offer, on_delete=models.SET_NULL, related_name="bookings", null=True, blank=True)
    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    booking_type = models.CharField(max_length=20, choices=BookingType.choices)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    car_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        indexes = [models.Index(fields=["car", "start_at", "end_at", "status"])]
