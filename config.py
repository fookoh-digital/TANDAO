# app/config.py
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # App Metadata
    APP_NAME = os.environ.get('APP_NAME', 'TANDAO')
    APP_DESCRIPTION = os.environ.get('APP_DESCRIPTION', 
        'Trend Analysis and Network Discovery for Online Analytics')
    APP_VERSION = os.environ.get('APP_VERSION', '1.0.0')
    
    # Core Configuration
    SECRET_KEY = os.environ.get('SECRET_KEY')
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Redis and Caching
    REDIS_URL = os.environ.get('REDIS_URL')
    CACHE_TYPE = 'RedisCache'
    CACHE_REDIS_URL = REDIS_URL
    CACHE_DEFAULT_TIMEOUT = 300
    
    # Rate Limiting
    RATELIMIT_STORAGE_URL = REDIS_URL
    RATELIMIT_STRATEGY = 'fixed-window'
    RATELIMIT_DEFAULT = os.environ.get('RATE_LIMIT_DEFAULT', '100 per hour')
    
    # Security
    SESSION_COOKIE_NAME = os.environ.get('SESSION_COOKIE_NAME', 'tandao_session')
    SESSION_COOKIE_SECURE = os.environ.get('FLASK_ENV') == 'production'
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # Analytics Settings
    MAX_POSTS_PER_REQUEST = 200
    ANALYSIS_LIMIT = os.environ.get('ANALYSIS_LIMIT_PER_USER', '5 per hour')
    
    # Social Media APIs
    TWITTER_API_KEY = os.environ.get('TWITTER_API_KEY')
    TWITTER_API_SECRET = os.environ.get('TWITTER_API_SECRET')
    INSTAGRAM_USERNAME = os.environ.get('INSTAGRAM_USERNAME')
    INSTAGRAM_PASSWORD = os.environ.get('INSTAGRAM_PASSWORD')

class ProductionConfig(Config):
    FLASK_ENV = 'production'
    DEBUG = False
    TESTING = False
    SERVER_NAME = os.environ.get('SERVER_NAME')

class DevelopmentConfig(Config):
    FLASK_ENV = 'development'
    DEBUG = True
    SQLALCHEMY_ECHO = True

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False