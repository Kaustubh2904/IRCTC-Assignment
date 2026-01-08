"""
URL configuration for trains app.
"""
from django.urls import path
from .views import TrainSearchView, TrainManageView

urlpatterns = [
    path('trains/search/', TrainSearchView.as_view(), name='train-search'),
    path('trains/', TrainManageView.as_view(), name='train-manage'),
]
