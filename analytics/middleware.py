"""
Middleware for logging API requests to MongoDB.
"""
import time
import logging
from django.utils.deprecation import MiddlewareMixin
from .mongo_utils import get_mongo_db

logger = logging.getLogger(__name__)


class APILoggingMiddleware(MiddlewareMixin):
    """
    Middleware to log API requests to MongoDB.
    Logs endpoint, params, user_id, and execution time.
    """
    
    def process_request(self, request):
        """Store request start time."""
        request._start_time = time.time()
        return None
    
    def process_response(self, request, response):
        """Log API request details to MongoDB."""
        # Only log API endpoints
        if not request.path.startswith('/api/'):
            return response
        
        # Skip admin and static requests
        if request.path.startswith('/admin/') or request.path.startswith('/static/'):
            return response
        
        try:
            # Calculate execution time
            execution_time = time.time() - getattr(request, '_start_time', time.time())
            
            # Prepare log data
            log_data = {
                'endpoint': request.path,
                'method': request.method,
                'query_params': dict(request.GET),
                'user_id': request.user.id if request.user.is_authenticated else None,
                'user_email': request.user.email if request.user.is_authenticated else None,
                'execution_time': round(execution_time, 4),
                'status_code': response.status_code,
                'timestamp': time.time(),
                'ip_address': self.get_client_ip(request),
            }
            
            # Log to MongoDB
            db = get_mongo_db()
            if db is not None:
                db.api_logs.insert_one(log_data)
            else:
                logger.warning("MongoDB not available for logging")
        
        except Exception as e:
            logger.error(f"Error logging to MongoDB: {str(e)}")
        
        return response
    
    @staticmethod
    def get_client_ip(request):
        """Get client IP address from request."""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
