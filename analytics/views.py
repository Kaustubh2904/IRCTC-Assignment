"""
Views for analytics and reporting.
"""
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample
from .mongo_utils import get_mongo_db
import logging

logger = logging.getLogger(__name__)


class TopRoutesAnalyticsView(APIView):
    """
    GET /api/analytics/top-routes/
    Aggregate data from MongoDB logs and return top 5 most searched routes.
    """
    permission_classes = (IsAuthenticated,)
    
    @extend_schema(
        tags=['Analytics'],
        summary='Get top searched routes',
        description='Returns the top 5 most searched source-destination routes based on MongoDB API logs.',
        responses={
            200: OpenApiResponse(
                description='Top routes retrieved successfully',
                examples=[
                    OpenApiExample(
                        'Success Response',
                        value={
                            'success': True,
                            'message': 'Top routes retrieved successfully',
                            'data': {
                                'top_routes': [
                                    {
                                        'route': {
                                            'source': 'Mumbai',
                                            'destination': 'Delhi'
                                        },
                                        'search_count': 45,
                                        'avg_execution_time': 0.0234,
                                        'unique_users_count': 12
                                    },
                                    {
                                        'route': {
                                            'source': 'Delhi',
                                            'destination': 'Bangalore'
                                        },
                                        'search_count': 32,
                                        'avg_execution_time': 0.0189,
                                        'unique_users_count': 8
                                    }
                                ],
                                'total_count': 2
                            }
                        }
                    )
                ]
            ),
            503: OpenApiResponse(description='MongoDB connection not available'),
        }
    )
    def get(self, request):
        """Get top 5 most searched source-destination routes."""
        try:
            db = get_mongo_db()
            
            if db is None:
                return Response({
                    'success': False,
                    'error': {
                        'message': 'MongoDB connection not available'
                    }
                }, status=status.HTTP_503_SERVICE_UNAVAILABLE)
            
            # Aggregate pipeline to find top routes
            pipeline = [
                {
                    '$match': {
                        'endpoint': '/api/trains/search/',
                        'method': 'GET',
                        'query_params.source': {'$exists': True},
                        'query_params.destination': {'$exists': True}
                    }
                },
                {
                    '$group': {
                        '_id': {
                            'source': '$query_params.source',
                            'destination': '$query_params.destination'
                        },
                        'search_count': {'$sum': 1},
                        'avg_execution_time': {'$avg': '$execution_time'},
                        'unique_users': {'$addToSet': '$user_id'}
                    }
                },
                {
                    '$project': {
                        '_id': 0,
                        'route': {
                            'source': {'$arrayElemAt': ['$_id.source', 0]},
                            'destination': {'$arrayElemAt': ['$_id.destination', 0]}
                        },
                        'search_count': 1,
                        'avg_execution_time': {'$round': ['$avg_execution_time', 4]},
                        'unique_users_count': {'$size': '$unique_users'}
                    }
                },
                {
                    '$sort': {'search_count': -1}
                },
                {
                    '$limit': 5
                }
            ]
            
            # Execute aggregation
            results = list(db.api_logs.aggregate(pipeline))
            
            return Response({
                'success': True,
                'message': 'Top routes retrieved successfully',
                'data': {
                    'top_routes': results,
                    'total_count': len(results)
                }
            }, status=status.HTTP_200_OK)
        
        except Exception as e:
            logger.error(f"Error fetching top routes: {str(e)}")
            return Response({
                'success': False,
                'error': {
                    'message': 'Error fetching analytics data',
                    'details': str(e)
                }
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
