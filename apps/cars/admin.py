from django.contrib import admin

from apps.cars.models import Car, CarImage

admin.site.register(Car)
admin.site.register(CarImage)
