"""
Train models for IRCTC system.
"""
from django.db import models
from django.core.validators import MinValueValidator


class Train(models.Model):
    """Model representing a train with route and seat information."""
    
    train_number = models.CharField(max_length=10, unique=True, db_index=True)
    name = models.CharField(max_length=255)
    source = models.CharField(max_length=100, db_index=True)
    destination = models.CharField(max_length=100, db_index=True)
    departure_time = models.TimeField()
    arrival_time = models.TimeField()
    total_seats = models.IntegerField(validators=[MinValueValidator(1)])
    available_seats = models.IntegerField(validators=[MinValueValidator(0)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'trains'
        verbose_name = 'train'
        verbose_name_plural = 'trains'
        ordering = ['train_number']
        indexes = [
            models.Index(fields=['source', 'destination']),
            models.Index(fields=['train_number']),
        ]
    
    def __str__(self):
        return f"{self.train_number} - {self.name}"
    
    def save(self, *args, **kwargs):
        """Ensure available_seats doesn't exceed total_seats."""
        if self.available_seats > self.total_seats:
            self.available_seats = self.total_seats
        super().save(*args, **kwargs)
