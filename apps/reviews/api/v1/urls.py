from django.urls import path

from .views import FavoriteDeleteView, FavoriteListCreateView, ReviewCreateView

urlpatterns = [
    path("reviews/", ReviewCreateView.as_view(), name="review_create"),
    path("favorites/", FavoriteListCreateView.as_view(), name="favorite_list_create"),
    path("favorites/<int:pk>/", FavoriteDeleteView.as_view(), name="favorite_delete"),
]
