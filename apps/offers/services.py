from decimal import Decimal

from django.utils import timezone
from rest_framework.exceptions import ValidationError

from apps.offers.models import Offer


class OfferService:
    @staticmethod
    def get_valid_offer_by_code(code: str):
        now = timezone.now()
        offer = Offer.objects.filter(code=code, is_active=True, valid_from__lte=now, valid_to__gte=now).first()
        if not offer:
            raise ValidationError("Invalid or expired coupon code.")
        return offer

    @staticmethod
    def calculate_discount(offer: Offer, base_amount: Decimal) -> Decimal:
        if offer.discount_type == Offer.DiscountType.PERCENT:
            discount = (base_amount * offer.value) / Decimal("100")
        else:
            discount = offer.value
        if discount < 0:
            return Decimal("0.00")
        return min(discount, base_amount)
