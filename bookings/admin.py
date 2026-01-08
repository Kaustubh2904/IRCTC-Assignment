from django.contrib import admin
from .models import Booking


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    """Admin configuration for Booking model."""
    
    list_display = ('id', 'user', 'train', 'seats_booked', 'status', 'journey_date', 'booking_date')
    list_filter = ('status', 'journey_date', 'booking_date')
    search_fields = ('user__email', 'train__train_number', 'train__name')
    ordering = ('-booking_date',)
    readonly_fields = ('booking_date',)
    
    fieldsets = (
        ('Booking Information', {
            'fields': ('user', 'train', 'seats_booked', 'status')
        }),
        ('Journey Details', {
            'fields': ('journey_date', 'total_amount')
        }),
        ('Timestamps', {
            'fields': ('booking_date',),
            'classes': ('collapse',)
        }),
    )
