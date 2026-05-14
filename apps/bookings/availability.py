from datetime import timedelta

from django.utils import timezone

from apps.bookings.models import Booking
from apps.cars.models import Car


class AvailabilityService:
    ACTIVE_STATUSES = [Booking.Status.PENDING, Booking.Status.CONFIRMED, Booking.Status.ONGOING]

    @classmethod
    def is_available(cls, *, car, start_at, end_at):
        if start_at >= end_at or start_at <= timezone.now():
            return False
        overlap = Booking.objects.filter(
            car=car,
            status__in=cls.ACTIVE_STATUSES,
            start_at__lt=end_at,
            end_at__gt=start_at,
        ).exists()
        return not overlap and car.status == Car.Status.AVAILABLE

    @classmethod
    def suggest_alternate_slots(cls, *, car, start_at, end_at, limit=3):
        duration = end_at - start_at
        suggestions = []
        pointer = end_at
        for _ in range(24):
            candidate_start = pointer
            candidate_end = candidate_start + duration
            if cls.is_available(car=car, start_at=candidate_start, end_at=candidate_end):
                suggestions.append({"start_at": candidate_start, "end_at": candidate_end})
                if len(suggestions) >= limit:
                    break
            pointer = pointer + timedelta(hours=1)
        return suggestions

    @classmethod
    def suggest_similar_cars(cls, *, car, start_at, end_at, limit=5):
        qs = Car.objects.filter(
            status=Car.Status.AVAILABLE,
            fuel_type=car.fuel_type,
            transmission=car.transmission,
            seating_capacity=car.seating_capacity,
        ).exclude(id=car.id)
        result = []
        for candidate in qs[:20]:
            if cls.is_available(car=candidate, start_at=start_at, end_at=end_at):
                result.append(candidate)
            if len(result) >= limit:
                break
        return result
