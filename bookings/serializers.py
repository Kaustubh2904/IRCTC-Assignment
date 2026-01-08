"""
Serializers for booking management.
"""
from rest_framework import serializers
from django.db import transaction
from .models import Booking
from trains.models import Train
from trains.serializers import TrainSerializer


class BookingCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating bookings."""
    
    train_id = serializers.IntegerField(write_only=True)
    
    class Meta:
        model = Booking
        fields = ('id', 'train_id', 'seats_booked', 'journey_date', 'status', 'total_amount', 'booking_date')
        read_only_fields = ('id', 'status', 'total_amount', 'booking_date')
    
    def validate(self, attrs):
        """Validate booking data."""
        train_id = attrs.get('train_id')
        seats_booked = attrs.get('seats_booked')
        
        # Check if train exists
        try:
            train = Train.objects.get(id=train_id)
        except Train.DoesNotExist:
            raise serializers.ValidationError({
                'train_id': 'Train not found.'
            })
        
        # Check seat availability
        if train.available_seats < seats_booked:
            raise serializers.ValidationError({
                'seats_booked': f'Only {train.available_seats} seats available. Cannot book {seats_booked} seats.'
            })
        
        attrs['train'] = train
        return attrs
    
    def create(self, validated_data):
        """Create booking and update train seats atomically."""
        train = validated_data.pop('train')
        validated_data.pop('train_id')
        
        with transaction.atomic():
            # Lock the train row for update
            train = Train.objects.select_for_update().get(id=train.id)
            
            # Double-check availability
            if train.available_seats < validated_data['seats_booked']:
                raise serializers.ValidationError({
                    'seats_booked': 'Seats no longer available.'
                })
            
            # Create booking
            booking = Booking.objects.create(
                train=train,
                **validated_data
            )
            
            # Deduct seats
            train.available_seats -= validated_data['seats_booked']
            train.save()
        
        return booking


class BookingSerializer(serializers.ModelSerializer):
    """Serializer for displaying booking details."""
    
    train = TrainSerializer(read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)
    user_name = serializers.CharField(source='user.name', read_only=True)
    
    class Meta:
        model = Booking
        fields = (
            'id',
            'user_email',
            'user_name',
            'train',
            'seats_booked',
            'status',
            'journey_date',
            'total_amount',
            'booking_date',
        )
        read_only_fields = fields
