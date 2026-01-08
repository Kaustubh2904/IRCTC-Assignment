"""
Views for train management and search.
"""
from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.db.models import Q
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse, OpenApiExample

from .models import Train
from .serializers import TrainSerializer, TrainSearchSerializer
from .permissions import IsAdminUser


class TrainSearchView(generics.ListAPIView):
    """
    GET /api/trains/search/?source=<source>&destination=<destination>&date=<date>&limit=<limit>&offset=<offset>
    Search trains between two stations with optional filters.
    """
    serializer_class = TrainSerializer
    permission_classes = (IsAuthenticated,)
    
    @extend_schema(
        tags=['Trains'],
        summary='Search trains',
        description='Search for trains between source and destination stations.',
        parameters=[
            OpenApiParameter(
                name='source',
                description='Source station name',
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name='destination',
                description='Destination station name',
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name='date',
                description='Travel date (YYYY-MM-DD) - optional',
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name='limit',
                description='Number of results per page (default: 10)',
                required=False,
                type=int,
            ),
            OpenApiParameter(
                name='offset',
                description='Offset for pagination (default: 0)',
                required=False,
                type=int,
            ),
        ],
        responses={
            200: OpenApiResponse(
                description='Train search results',
                response=TrainSerializer(many=True),
            ),
            400: OpenApiResponse(description='Missing required parameters'),
        }
    )
    def get(self, request, *args, **kwargs):
        """Search trains between source and destination."""
        return self.list(request, *args, **kwargs)
    
    def get_queryset(self):
        """Filter trains based on search parameters."""
        source = self.request.query_params.get('source', '').strip()
        destination = self.request.query_params.get('destination', '').strip()
        
        if not source or not destination:
            return Train.objects.none()
        
        queryset = Train.objects.filter(
            source__iexact=source,
            destination__iexact=destination
        )
        
        return queryset
    
    def list(self, request, *args, **kwargs):
        """Return search results with success wrapper."""
        # Validate search parameters
        search_serializer = TrainSearchSerializer(data=request.query_params)
        if not search_serializer.is_valid():
            return Response({
                'success': False,
                'error': {
                    'message': 'Invalid search parameters',
                    'details': search_serializer.errors
                }
            }, status=status.HTTP_400_BAD_REQUEST)
        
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


class TrainManageView(generics.ListCreateAPIView):
    """
    POST /api/trains/
    Admin only - Create or update train details.
    """
    queryset = Train.objects.all()
    serializer_class = TrainSerializer
    permission_classes = (IsAdminUser,)
    
    @extend_schema(
        tags=['Trains'],
        summary='Create or update train',
        description='Admin only: Create a new train or update existing train details.',
        request=TrainSerializer,
        responses={
            201: OpenApiResponse(
                description='Train created successfully',
                response=TrainSerializer,
            ),
            200: OpenApiResponse(
                description='Train updated successfully',
                response=TrainSerializer,
            ),
            400: OpenApiResponse(description='Validation error'),
            403: OpenApiResponse(description='Admin access required'),
        }
    )
    def create(self, request, *args, **kwargs):
        """Create or update a train."""
        train_number = request.data.get('train_number')
        
        # Check if train exists
        if train_number:
            try:
                train = Train.objects.get(train_number=train_number)
                # Update existing train
                serializer = self.get_serializer(train, data=request.data, partial=True)
                serializer.is_valid(raise_exception=True)
                serializer.save()
                
                return Response({
                    'success': True,
                    'message': 'Train updated successfully',
                    'data': serializer.data
                }, status=status.HTTP_200_OK)
            except Train.DoesNotExist:
                pass
        
        # Create new train
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response({
            'success': True,
            'message': 'Train created successfully',
            'data': serializer.data
        }, status=status.HTTP_201_CREATED)
