from rest_framework import serializers


class AvailabilityCheckSerializer(serializers.Serializer):
    car_id = serializers.IntegerField()
    start_at = serializers.DateTimeField()
    end_at = serializers.DateTimeField()
