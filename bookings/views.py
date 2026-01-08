"""
Views for booking management.
"""
from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample

from .models import Booking
from .serializers import BookingCreateSerializer, BookingSerializer


class BookingCreateView(generics.CreateAPIView):
    """
    POST /api/bookings/
    Book seats on a train with seat availability validation.
    """
    serializer_class = BookingCreateSerializer
    permission_classes = (IsAuthenticated,)
    
    @extend_schema(
        tags=['Bookings'],
        summary='Create a booking',
        description='Book seats on a train. Validates seat availability before confirming.',
        request=BookingCreateSerializer,
        responses={
            201: OpenApiResponse(
                description='Booking successful',
                response=BookingSerializer,
            ),
            400: OpenApiResponse(description='Validation error or insufficient seats'),
            404: OpenApiResponse(description='Train not found'),
        }
    )
    def create(self, request, *args, **kwargs):
        """Create a new booking."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Add user to the booking
        booking = serializer.save(user=request.user)
        
        # Return booking details with train information
        booking_serializer = BookingSerializer(booking)
        
        return Response({
            'success': True,
            'message': 'Booking confirmed successfully',
            'data': booking_serializer.data
        }, status=status.HTTP_201_CREATED)


class UserBookingsView(generics.ListAPIView):
    """
    GET /api/bookings/my/
    Return all bookings of the logged-in user with train details.
    """
    serializer_class = BookingSerializer
    permission_classes = (IsAuthenticated,)
    
    @extend_schema(
        tags=['Bookings'],
        summary='Get my bookings',
        description='Retrieve all bookings made by the authenticated user.',
        responses={
            200: OpenApiResponse(
                description='User bookings retrieved successfully',
                response=BookingSerializer(many=True),
            ),
        }
    )
    def get(self, request, *args, **kwargs):
        """Get all bookings of the logged-in user."""
        return self.list(request, *args, **kwargs)
    
    def get_queryset(self):
        """Return bookings for the current user."""
        return Booking.objects.filter(
            user=self.request.user
        ).select_related('train', 'user').order_by('-booking_date')
    
    def list(self, request, *args, **kwargs):
        """Return user bookings with success wrapper."""
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response({
                'success': True,
                'data': serializer.data
            })
        
        serializer = self.get_serializer(queryset, many=True)
        return Response({
            'success': True,
            'data': serializer.data,
            'count': queryset.count()
        })
