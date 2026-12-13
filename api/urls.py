from django.urls import path

from . import views

urlpatterns = [
    path("health", views.health),
    path("products", views.products),
    path("products/<int:pid>", views.product_detail),
    path("slow", views.slow),
    path("protected", views.protected),
]
