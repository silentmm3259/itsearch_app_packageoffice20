#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Authentication System Configuration

Centralized configuration for the unified authentication system.
"""

import os
from datetime import timedelta

class AuthConfig:
    """Authentication system configuration"""
    
    # Database Configuration
    DEFAULT_DB_PATH = 'db/encrypted_data_center.db'
    BACKUP_DB_PATH = 'db/auth_backup.db'
    
    # Password Security
    PASSWORD_MIN_LENGTH = 8
    PASSWORD_MAX_LENGTH = 128
    PASSWORD_REQUIRE_UPPERCASE = True
    PASSWORD_REQUIRE_LOWERCASE = True
    PASSWORD_REQUIRE_DIGITS = True
    PASSWORD_REQUIRE_SPECIAL_CHARS = True
    PASSWORD_SPECIAL_CHARS = "!@#$%^&*()_+-=[]{}|;:,.<>?"
    
    # Hashing Configuration
    SALT_LENGTH = 32
    HASH_ITERATIONS = 100000
    HASH_ALGORITHM = 'pbkdf2_hmac'
    HASH_DIGEST = 'sha256'
    
    # Account Security
    MAX_LOGIN_ATTEMPTS = 5
    LOCKOUT_DURATION_MINUTES = 30
    PASSWORD_HISTORY_COUNT = 5  # Remember last 5 passwords
    
    # Session Management
    SESSION_TIMEOUT_HOURS = 8
    SESSION_CLEANUP_INTERVAL_HOURS = 24
    JWT_SECRET_KEY = None  # Will be generated if not set
    JWT_ALGORITHM = 'HS256'
    
    # Logging Configuration
    LOG_LEVEL = 'INFO'
    LOG_FILE = 'logs/auth_system.log'
    LOG_MAX_SIZE = 10 * 1024 * 1024  # 10MB
    LOG_BACKUP_COUNT = 5
    
    # Security Features
    ENABLE_2FA = False  # Two-factor authentication (future feature)
    ENABLE_IP_WHITELIST = False
    ENABLE_RATE_LIMITING = True
    RATE_LIMIT_REQUESTS = 100
    RATE_LIMIT_WINDOW_MINUTES = 15
    
    # Default Users (for initial setup)
    DEFAULT_USERS = [
        {
            'username': 'admin',
            'password': 'Admin@2025!',
            'role': 'admin',
            'force_password_change': True
        },
        {
            'username': 'root',
            'password': 'Root@2025!',
            'role': 'root',
            'force_password_change': True
        }
    ]
    
    # Migration Settings
    MIGRATION_BACKUP_DIR = 'migration_backups'
    MIGRATION_LOG_FILE = 'logs/migration.log'
    
    @classmethod
    def get_db_path(cls) -> str:
        """Get database path with environment variable support"""
        return os.getenv('AUTH_DB_PATH', cls.DEFAULT_DB_PATH)
    
    @classmethod
    def get_jwt_secret(cls) -> str:
        """Get JWT secret key"""
        if cls.JWT_SECRET_KEY:
            return cls.JWT_SECRET_KEY
        
        # Try to get from environment
        secret = os.getenv('JWT_SECRET_KEY')
        if secret:
            return secret
            
        # Generate a new secret (should be stored securely in production)
        import secrets
        return secrets.token_urlsafe(32)
    
    @classmethod
    def get_lockout_duration(cls) -> timedelta:
        """Get account lockout duration"""
        return timedelta(minutes=cls.LOCKOUT_DURATION_MINUTES)
    
    @classmethod
    def get_session_timeout(cls) -> timedelta:
        """Get session timeout duration"""
        return timedelta(hours=cls.SESSION_TIMEOUT_HOURS)
    
    @classmethod
    def validate_password_policy(cls, password: str) -> tuple[bool, str]:
        """Validate password against policy"""
        if len(password) < cls.PASSWORD_MIN_LENGTH:
            return False, f"رمز عبور باید حداقل {cls.PASSWORD_MIN_LENGTH} کاراکتر باشد"
            
        if len(password) > cls.PASSWORD_MAX_LENGTH:
            return False, f"رمز عبور نباید بیش از {cls.PASSWORD_MAX_LENGTH} کاراکتر باشد"
            
        if cls.PASSWORD_REQUIRE_UPPERCASE and not any(c.isupper() for c in password):
            return False, "رمز عبور باید شامل حداقل یک حرف بزرگ باشد"
            
        if cls.PASSWORD_REQUIRE_LOWERCASE and not any(c.islower() for c in password):
            return False, "رمز عبور باید شامل حداقل یک حرف کوچک باشد"
            
        if cls.PASSWORD_REQUIRE_DIGITS and not any(c.isdigit() for c in password):
            return False, "رمز عبور باید شامل حداقل یک عدد باشد"
            
        if cls.PASSWORD_REQUIRE_SPECIAL_CHARS and not any(c in cls.PASSWORD_SPECIAL_CHARS for c in password):
            return False, f"رمز عبور باید شامل حداقل یک کاراکتر ویژه باشد ({cls.PASSWORD_SPECIAL_CHARS[:10]}...)"
            
        return True, "رمز عبور معتبر است"
    
    @classmethod
    def create_directories(cls):
        """Create necessary directories"""
        directories = [
            os.path.dirname(cls.DEFAULT_DB_PATH),
            os.path.dirname(cls.LOG_FILE),
            cls.MIGRATION_BACKUP_DIR,
            os.path.dirname(cls.MIGRATION_LOG_FILE)
        ]
        
        for directory in directories:
            if directory and not os.path.exists(directory):
                os.makedirs(directory, exist_ok=True)

# Environment-specific configurations
class DevelopmentConfig(AuthConfig):
    """Development environment configuration"""
    LOG_LEVEL = 'DEBUG'
    SESSION_TIMEOUT_HOURS = 24  # Longer sessions for development
    MAX_LOGIN_ATTEMPTS = 10  # More lenient for development

class ProductionConfig(AuthConfig):
    """Production environment configuration"""
    LOG_LEVEL = 'WARNING'
    SESSION_TIMEOUT_HOURS = 4  # Shorter sessions for security
    MAX_LOGIN_ATTEMPTS = 3  # Stricter for production
    ENABLE_RATE_LIMITING = True
    PASSWORD_MIN_LENGTH = 12  # Stronger passwords in production

class TestingConfig(AuthConfig):
    """Testing environment configuration"""
    DEFAULT_DB_PATH = ':memory:'  # In-memory database for tests
    LOG_LEVEL = 'CRITICAL'
    SESSION_TIMEOUT_HOURS = 1
    MAX_LOGIN_ATTEMPTS = 3

# Configuration factory
def get_config(environment: str = None) -> AuthConfig:
    """Get configuration based on environment"""
    if not environment:
        environment = os.getenv('AUTH_ENV', 'development').lower()
    
    configs = {
        'development': DevelopmentConfig,
        'production': ProductionConfig,
        'testing': TestingConfig
    }
    
    config_class = configs.get(environment, DevelopmentConfig)
    config = config_class()
    
    # Create necessary directories
    config.create_directories()
    
    return config

# Global configuration instance
auth_config = get_config()
