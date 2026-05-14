from rest_framework import generics

from apps.core.permissions import IsCustomer
from apps.reviews.models import Favorite, Review
from .serializers import FavoriteSerializer, ReviewSerializer


class ReviewCreateView(generics.CreateAPIView):
    permission_classes = [IsCustomer]
    serializer_class = ReviewSerializer


class FavoriteListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsCustomer]
    serializer_class = FavoriteSerializer

    def get_queryset(self):
        return Favorite.objects.select_related("car").filter(user=self.request.user).order_by("-created_at")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class FavoriteDeleteView(generics.DestroyAPIView):
    permission_classes = [IsCustomer]
    serializer_class = FavoriteSerializer

    def get_queryset(self):
        return Favorite.objects.filter(user=self.request.user)
