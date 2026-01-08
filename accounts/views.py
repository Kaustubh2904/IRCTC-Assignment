"""
Views for user authentication - registration and login.
"""
from rest_framework import status, generics
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework_simplejwt.views import TokenObtainPairView
from django.contrib.auth import get_user_model
from drf_spectacular.utils import extend_schema, OpenApiResponse, OpenApiExample

from .serializers import (
    UserRegistrationSerializer,
    UserLoginSerializer,
    UserSerializer
)

User = get_user_model()


class UserRegistrationView(generics.CreateAPIView):
    """
    POST /api/register/
    Register a new user and return JWT tokens.
    """
    queryset = User.objects.all()
    permission_classes = (AllowAny,)
    serializer_class = UserRegistrationSerializer
    
    @extend_schema(
        tags=['Authentication'],
        summary='Register a new user',
        description='Create a new user account and receive JWT access and refresh tokens.',
        request=UserRegistrationSerializer,
        responses={
            201: OpenApiResponse(
                description='User registered successfully',
                examples=[
                    OpenApiExample(
                        'Success Response',
                        value={
                            'success': True,
                            'message': 'User registered successfully',
                            'data': {
                                'user': {
                                    'id': 1,
                                    'name': 'John Doe',
                                    'email': 'john@example.com',
                                    'role': 'USER'
                                },
                                'tokens': {
                                    'access': 'eyJ0eXAiOiJKV1QiLCJhbGc...',
                                    'refresh': 'eyJ0eXAiOiJKV1QiLCJhbGc...'
                                }
                            }
                        }
                    )
                ]
            ),
            400: OpenApiResponse(description='Validation error'),
        }
    )
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        
        # Generate JWT tokens for the new user
        from rest_framework_simplejwt.tokens import RefreshToken
        refresh = RefreshToken.for_user(user)
        
        user_data = UserSerializer(user).data
        
        return Response({
            'success': True,
            'message': 'User registered successfully',
            'data': {
                'user': user_data,
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                }
            }
        }, status=status.HTTP_201_CREATED)


class UserLoginView(TokenObtainPairView):
    """
    POST /api/login/
    Login with email and password, return JWT tokens.
    """
    permission_classes = (AllowAny,)
    serializer_class = UserLoginSerializer
    
    @extend_schema(
        tags=['Authentication'],
        summary='User login',
        description='Authenticate with email and password to receive JWT tokens.',
        request=UserLoginSerializer,
        responses={
            200: OpenApiResponse(
                description='Login successful',
                examples=[
                    OpenApiExample(
                        'Success Response',
                        value={
                            'success': True,
                            'message': 'Login successful',
                            'data': {
                                'user': {
                                    'id': 1,
                                    'name': 'John Doe',
                                    'email': 'john@example.com',
                                    'role': 'USER'
                                },
                                'tokens': {
                                    'access': 'eyJ0eXAiOiJKV1QiLCJhbGc...',
                                    'refresh': 'eyJ0eXAiOiJKV1QiLCJhbGc...'
                                }
                            }
                        }
                    )
                ]
            ),
            401: OpenApiResponse(description='Invalid credentials'),
        }
    )
    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        try:
            serializer.is_valid(raise_exception=True)
        except Exception as e:
            return Response({
                'success': False,
                'error': {
                    'message': 'Invalid credentials',
                    'details': str(e)
                }
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        return Response({
            'success': True,
            'message': 'Login successful',
            'data': {
                'user': serializer.validated_data['user'],
                'tokens': {
                    'refresh': serializer.validated_data['refresh'],
                    'access': serializer.validated_data['access'],
                }
            }
        }, status=status.HTTP_200_OK)
