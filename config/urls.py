from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("dashboard/", include("apps.dashboard.urls")),
    path("api/v1/auth/", include("apps.users.api.v1.urls")),
    path("api/v1/cars/", include("apps.cars.api.v1.urls")),
    path("api/v1/drivers/", include("apps.drivers.api.v1.urls")),
    path("api/v1/bookings/", include("apps.bookings.api.v1.urls")),
    path("api/v1/payments/", include("apps.payments.api.v1.urls")),
    path("api/v1/offers/", include("apps.offers.api.v1.urls")),
    path("api/v1/dashboard/", include("apps.dashboard.api.v1.urls")),
    path("api/v1/", include("apps.reviews.api.v1.urls")),
]
