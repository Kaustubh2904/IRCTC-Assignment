"""
URL configuration for analytics app.
"""
from django.urls import path
from .views import TopRoutesAnalyticsView

urlpatterns = [
    path('analytics/top-routes/', TopRoutesAnalyticsView.as_view(), name='top-routes'),
]
