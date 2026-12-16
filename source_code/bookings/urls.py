from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("signup/", views.signup, name="signup"),
    path("resources/", views.resource_list, name="resource_list"),
    path("resources/add/", views.resource_create, name="resource_create"),
    path("resources/<str:pk>/edit/", views.resource_update, name="resource_update"),
    path("resources/<str:pk>/delete/", views.resource_delete, name="resource_delete"),
    path("book/<str:resource_id>/", views.booking_create, name="booking_create"),
    path("bookings/", views.booking_list, name="booking_list"),
    path("bookings/<str:pk>/", views.booking_detail, name="booking_detail"),
    path("bookings/<str:pk>/approve/", views.booking_approve, name="booking_approve"),
    path("bookings/<str:pk>/reject/", views.booking_reject, name="booking_reject"),
    path("bookings/<str:pk>/cancel/", views.booking_cancel, name="booking_cancel"),
]
