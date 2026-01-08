"""
MongoDB connection utility for analytics and logging.
"""
from pymongo import MongoClient
from django.conf import settings
import logging

logger = logging.getLogger(__name__)


class MongoDBConnection:
    """Singleton MongoDB connection manager."""
    
    _instance = None
    _client = None
    _db = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(MongoDBConnection, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialize MongoDB connection."""
        try:
            mongo_settings = settings.MONGODB_SETTINGS
            
            # Build connection string
            if mongo_settings.get('username') and mongo_settings.get('password'):
                connection_string = (
                    f"mongodb://{mongo_settings['username']}:{mongo_settings['password']}"
                    f"@{mongo_settings['host']}:{mongo_settings['port']}/{mongo_settings['database']}"
                )
            else:
                connection_string = (
                    f"mongodb://{mongo_settings['host']}:{mongo_settings['port']}"
                )
            
            self._client = MongoClient(connection_string)
            self._db = self._client[mongo_settings['database']]
            
            logger.info("MongoDB connection established successfully")
        except Exception as e:
            logger.error(f"MongoDB connection error: {str(e)}")
            self._client = None
            self._db = None
    
    @property
    def db(self):
        """Get database instance."""
        return self._db
    
    @property
    def client(self):
        """Get client instance."""
        return self._client
    
    def close(self):
        """Close MongoDB connection."""
        if self._client:
            self._client.close()
            logger.info("MongoDB connection closed")


def get_mongo_db():
    """Get MongoDB database instance."""
    mongo = MongoDBConnection()
    return mongo.db
