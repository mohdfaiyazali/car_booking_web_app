from rest_framework import generics, permissions

from apps.cars.models import Car
from apps.core.permissions import IsManagerOrAdmin
from .serializers import CarSerializer


class CarListView(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = CarSerializer
    queryset = Car.objects.prefetch_related("images").all()
    filterset_fields = ["brand", "model", "fuel_type", "transmission", "status", "seating_capacity"]
    search_fields = ["brand", "model"]
    ordering_fields = ["hourly_price", "price_24h", "created_at"]


class CarDetailView(generics.RetrieveAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = CarSerializer
    queryset = Car.objects.prefetch_related("images").all()


class ManagerCarListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsManagerOrAdmin]
    serializer_class = CarSerializer

    def get_queryset(self):
        return Car.objects.filter(owner=self.request.user).prefetch_related("images")

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)
