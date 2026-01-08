"""
Booking models for IRCTC system.
"""
from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator
from trains.models import Train


class Booking(models.Model):
    """Model representing a train booking."""
    
    class Status(models.TextChoices):
        CONFIRMED = 'CONFIRMED', 'Confirmed'
        CANCELLED = 'CANCELLED', 'Cancelled'
        PENDING = 'PENDING', 'Pending'
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='bookings'
    )
    train = models.ForeignKey(
        Train,
        on_delete=models.CASCADE,
        related_name='bookings'
    )
    seats_booked = models.IntegerField(validators=[MinValueValidator(1)])
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.CONFIRMED
    )
    booking_date = models.DateTimeField(auto_now_add=True)
    journey_date = models.DateField()
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    class Meta:
        db_table = 'bookings'
        verbose_name = 'booking'
        verbose_name_plural = 'bookings'
        ordering = ['-booking_date']
        indexes = [
            models.Index(fields=['user', 'booking_date']),
            models.Index(fields=['train']),
            models.Index(fields=['status']),
        ]
    
    def __str__(self):
        return f"Booking #{self.id} - {self.user.email} - {self.train.train_number}"
