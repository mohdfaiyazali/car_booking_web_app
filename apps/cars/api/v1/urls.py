from django.urls import path

from .views import CarDetailView, CarListView, ManagerCarListCreateView

urlpatterns = [
    path("", CarListView.as_view(), name="car_list"),
    path("<int:pk>/", CarDetailView.as_view(), name="car_detail"),
    path("manager/", ManagerCarListCreateView.as_view(), name="manager_car_list_create"),
]
