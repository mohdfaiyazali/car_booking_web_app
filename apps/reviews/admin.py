from django.contrib import admin

from apps.reviews.models import Favorite, Review

admin.site.register(Review)
admin.site.register(Favorite)
