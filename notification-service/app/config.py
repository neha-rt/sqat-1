"""Configuration for Notification Service"""
import os
from pathlib import Path


class Config:
    """Application configuration"""
    
    # Flask
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = FLASK_ENV == 'development'
    PORT = int(os.getenv('PORT', 5005))
    HOST = os.getenv('HOST', '0.0.0.0')
    
    # Database
    BASE_DIR = Path(__file__).parent.parent
    DATABASE_PATH = os.getenv('DATABASE_PATH', str(BASE_DIR / 'notifications.db'))
    
    # Logging
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    # Service
    SERVICE_NAME = 'notification-service'
    API_VERSION = 'v1'
    
    # Mock providers (for local testing)
    ENABLE_MOCK_PROVIDERS = os.getenv('ENABLE_MOCK_PROVIDERS', 'true').lower() == 'true'
    
    # Email settings (mock)
    EMAIL_FROM = os.getenv('EMAIL_FROM', 'noreply@ecommerce.local')
    
    # SMS settings (mock)
    SMS_FROM = os.getenv('SMS_FROM', '+1234567890')
    
    # Retry settings
    MAX_RETRIES = int(os.getenv('MAX_RETRIES', 3))
    RETRY_DELAY_SECONDS = int(os.getenv('RETRY_DELAY_SECONDS', 5))
    
    # Pagination
    DEFAULT_PAGE_SIZE = int(os.getenv('DEFAULT_PAGE_SIZE', 20))
    MAX_PAGE_SIZE = int(os.getenv('MAX_PAGE_SIZE', 100))


config = Config()
