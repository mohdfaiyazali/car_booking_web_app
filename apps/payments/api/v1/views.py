from rest_framework import generics, permissions, status
from rest_framework.response import Response

from apps.payments.models import Payment
from apps.payments.services import PaymentService
from .serializers import PaymentSerializer, PaymentWebhookSerializer


class PaymentCreateView(generics.CreateAPIView):
    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]


class PaymentWebhookView(generics.GenericAPIView):
    serializer_class = PaymentWebhookSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payment = Payment.objects.filter(pk=serializer.validated_data["payment_id"]).first()
        if not payment:
            return Response({"detail": "Payment not found."}, status=status.HTTP_404_NOT_FOUND)
        payment = PaymentService.handle_webhook(
            payment=payment,
            event=serializer.validated_data["event"],
            payload=serializer.validated_data,
        )
        return Response(PaymentSerializer(payment).data, status=status.HTTP_200_OK)
