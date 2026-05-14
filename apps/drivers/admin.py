from django.contrib import admin

from apps.drivers.models import Driver, DriverAssignment

admin.site.register(Driver)
admin.site.register(DriverAssignment)
