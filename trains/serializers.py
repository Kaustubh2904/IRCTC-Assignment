"""
Serializers for train management.
"""
from rest_framework import serializers
from .models import Train


class TrainSerializer(serializers.ModelSerializer):
    """Serializer for Train model."""
    
    class Meta:
        model = Train
        fields = (
            'id',
            'train_number',
            'name',
            'source',
            'destination',
            'departure_time',
            'arrival_time',
            'total_seats',
            'available_seats',
            'created_at',
            'updated_at',
        )
        read_only_fields = ('id', 'created_at', 'updated_at')
    
    def validate(self, attrs):
        """Validate train data."""
        if 'available_seats' in attrs and 'total_seats' in attrs:
            if attrs['available_seats'] > attrs['total_seats']:
                raise serializers.ValidationError({
                    'available_seats': 'Available seats cannot exceed total seats.'
                })
        
        return attrs


class TrainSearchSerializer(serializers.Serializer):
    """Serializer for train search parameters."""
    
    source = serializers.CharField(required=True, max_length=100)
    destination = serializers.CharField(required=True, max_length=100)
    date = serializers.DateField(required=False)
