from django.contrib import admin
from .models import Train


@admin.register(Train)
class TrainAdmin(admin.ModelAdmin):
    """Admin configuration for Train model."""
    
    list_display = ('train_number', 'name', 'source', 'destination', 'available_seats', 'total_seats', 'created_at')
    list_filter = ('source', 'destination', 'created_at')
    search_fields = ('train_number', 'name', 'source', 'destination')
    ordering = ('train_number',)
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Train Information', {
            'fields': ('train_number', 'name')
        }),
        ('Route Details', {
            'fields': ('source', 'destination', 'departure_time', 'arrival_time')
        }),
        ('Seat Information', {
            'fields': ('total_seats', 'available_seats')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
