from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.bookings.models import Booking
from apps.drivers.models import Driver, DriverAssignment
from apps.notifications.services import NotificationService
from apps.offers.services import OfferService


class BookingService:
    ACTIVE_STATUSES = [Booking.Status.PENDING, Booking.Status.CONFIRMED, Booking.Status.ONGOING]

    @classmethod
    @transaction.atomic
    def create_booking(cls, *, customer, car, start_at, end_at, booking_type, coupon_code=None, driver_id=None):
        if start_at >= end_at:
            raise ValidationError("End time must be greater than start time.")
        if start_at <= timezone.now():
            raise ValidationError("Start time must be in the future.")

        overlap = Booking.objects.select_for_update().filter(
            car=car,
            status__in=cls.ACTIVE_STATUSES,
            start_at__lt=end_at,
            end_at__gt=start_at,
        ).exists()
        if overlap:
            raise ValidationError("Car is not available for selected time range.")

        hours = Decimal((end_at - start_at).total_seconds()) / Decimal(3600)
        car_rate = Decimal(str(car.hourly_price))
        car_amount = hours * car_rate
        driver_amount = Decimal("0.00")
        selected_driver = None
        if booking_type == Booking.BookingType.WITH_DRIVER:
            if not driver_id:
                raise ValidationError("driver_id is required for WITH_DRIVER bookings.")
            selected_driver = Driver.objects.filter(id=driver_id).first()
            if not selected_driver:
                raise ValidationError("Invalid driver_id.")
            assignment = DriverAssignment.objects.filter(
                driver=selected_driver, car=car, is_active=True
            ).exists()
            if not assignment:
                raise ValidationError("Selected driver is not assigned to this car.")
            if selected_driver.status != Driver.Status.AVAILABLE:
                raise ValidationError("Selected driver is not available.")
            driver_rate = Decimal(str(selected_driver.hourly_charge))
            driver_amount = hours * driver_rate
        discount_amount = Decimal("0.00")
        offer = None
        if coupon_code:
            offer = OfferService.get_valid_offer_by_code(coupon_code)
            discount_amount = OfferService.calculate_discount(offer, car_amount)

        taxable_amount = car_amount + driver_amount - discount_amount
        tax_amount = taxable_amount * Decimal("0.18")
        total = taxable_amount + tax_amount

        booking = Booking.objects.create(
            customer=customer,
            car=car,
            driver=selected_driver,
            offer=offer,
            start_at=start_at,
            end_at=end_at,
            booking_type=booking_type,
            car_amount=car_amount,
            tax_amount=tax_amount,
            discount_amount=discount_amount,
            total_amount=total,
        )
        NotificationService.booking_created(booking)
        return booking

    @classmethod
    def cancel_booking(cls, *, booking: Booking, user):
        if booking.customer_id != user.id:
            raise ValidationError("You can only cancel your own booking.")
        if booking.status in [Booking.Status.CANCELLED, Booking.Status.COMPLETED]:
            raise ValidationError("This booking cannot be cancelled.")
        booking.status = Booking.Status.CANCELLED
        booking.save(update_fields=["status", "updated_at"])
        NotificationService.booking_cancelled(booking)
        return booking

    @classmethod
    def manager_update_status(cls, *, booking: Booking, manager, target_status: str):
        if booking.car.owner_id != manager.id and manager.role != "ADMIN":
            raise ValidationError("You can manage only your own car bookings.")

        allowed = {
            Booking.Status.PENDING: {Booking.Status.CONFIRMED, Booking.Status.CANCELLED},
            Booking.Status.CONFIRMED: {Booking.Status.ONGOING, Booking.Status.CANCELLED},
            Booking.Status.ONGOING: {Booking.Status.COMPLETED},
            Booking.Status.COMPLETED: set(),
            Booking.Status.CANCELLED: set(),
        }
        if target_status not in allowed.get(booking.status, set()):
            raise ValidationError(f"Cannot move booking from {booking.status} to {target_status}.")

        booking.status = target_status
        booking.save(update_fields=["status", "updated_at"])
        return booking
