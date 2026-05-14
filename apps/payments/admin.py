from django.contrib import admin

from apps.payments.models import Payment, PaymentTransaction

admin.site.register(Payment)
admin.site.register(PaymentTransaction)
