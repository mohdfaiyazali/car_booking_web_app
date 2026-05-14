from rest_framework import generics, permissions

from apps.offers.models import Offer
from .serializers import OfferSerializer


class OfferListView(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = OfferSerializer

    def get_queryset(self):
        return Offer.objects.filter(is_active=True).order_by("-created_at")
