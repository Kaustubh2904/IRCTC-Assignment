"""
URL configuration for bookings app.
"""
from django.urls import path
from .views import BookingCreateView, UserBookingsView

urlpatterns = [
    path('bookings/', BookingCreateView.as_view(), name='booking-create'),
    path('bookings/my/', UserBookingsView.as_view(), name='user-bookings'),
]
