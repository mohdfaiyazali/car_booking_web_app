from rest_framework import generics, permissions

from apps.core.permissions import IsManagerOrAdmin
from apps.drivers.models import Driver, DriverAssignment
from .serializers import DriverAssignmentSerializer, DriverSerializer


class DriverListCreateView(generics.ListCreateAPIView):
    permission_classes = [IsManagerOrAdmin]
    serializer_class = DriverSerializer

    def get_queryset(self):
        return Driver.objects.filter(owner=self.request.user)

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class DriverAssignmentCreateView(generics.CreateAPIView):
    permission_classes = [IsManagerOrAdmin]
    serializer_class = DriverAssignmentSerializer

    def get_queryset(self):
        return DriverAssignment.objects.all()
