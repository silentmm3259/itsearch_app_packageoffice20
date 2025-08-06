"""
Configuration and logging setup for the IT Search application.

This module provides centralized configuration management, logging setup,
and utility functions for the entire application.
"""

import os
import sys
import logging
import socket
import json
import traceback
import functools
from pathlib import Path
from datetime import datetime
from logging.handlers import RotatingFileHandler
from typing import Dict, Any, Optional, Callable, TypeVar, cast, Type, Tuple, Union
from dataclasses import dataclass
from enum import Enum

# Type variable for generic function wrapping
F = TypeVar('F', bound=Callable[..., Any])

# Custom log level for audit logging
AUDIT_LEVEL = 25
logging.addLevelName(AUDIT_LEVEL, 'AUDIT')

def audit(self: logging.Logger, message: str, *args: Any, **kwargs: Any) -> None:
    """Log 'message % args' with severity 'AUDIT'."""
    if self.isEnabledFor(AUDIT_LEVEL):
        self._log(AUDIT_LEVEL, message, args, **kwargs)

# Add audit method to Logger class
logging.Logger.audit = audit  # type: ignore

class Environment(Enum):
    """Application environment types"""
    DEVELOPMENT = "development"
    PRODUCTION = "production"
    TESTING = "testing"

@dataclass
class DatabaseConfig:
    """Database configuration settings"""
    path: str
    backup_dir: str
    max_connections: int = 10
    timeout: int = 30

@dataclass
class SecurityConfig:
    """Security configuration settings"""
    hash_iterations: int = 100000
    salt_length: int = 32
    min_password_length: int = 8
    require_uppercase: bool = True
    require_lowercase: bool = True
    require_digits: bool = True
    require_special_chars: bool = True
    password_history_size: int = 5
    max_login_attempts: int = 5
    lockout_minutes: int = 15
    session_timeout_minutes: int = 30

@dataclass
class LoggingConfig:
    """Logging configuration settings"""
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    date_format: str = "%Y-%m-%d %H:%M:%S"
    max_size: int = 10 * 1024 * 1024  # 10MB
    backup_count: int = 5

class AppConfig:
    """Main application configuration class"""
    
    def __init__(self, environment: Environment = Environment.DEVELOPMENT):
        self.environment = environment
        self._setup_paths()
        self._setup_configs()
        self._setup_logging()
    
    def _setup_paths(self):
        """Setup application paths"""
        # Get the directory where the script is located
        if getattr(sys, 'frozen', False):
            # Running in a bundle
            self.base_dir = Path(sys._MEIPASS) if hasattr(sys, '_MEIPASS') else Path(sys.executable).parent
        else:
            # Running in a normal Python environment
            self.base_dir = Path(__file__).parent.parent.parent.absolute()
        
        # Create necessary directories
        self.db_dir = self.base_dir / "db"
        self.log_dir = self.base_dir / "logs"
        self.assets_dir = self.base_dir / "assets"
        self.photos_dir = self.base_dir / "photos"
        
        for directory in [self.db_dir, self.log_dir, self.assets_dir, self.photos_dir]:
            directory.mkdir(exist_ok=True)
    
    def _setup_configs(self):
        """Setup configuration objects"""
        self.database = DatabaseConfig(
            path=str(self.db_dir / "encrypted_data_center.db"),
            backup_dir=str(self.db_dir / "backups")
        )
        
        self.security = SecurityConfig()
        
        self.logging = LoggingConfig()
        
        # Network configuration
        self._setup_network_config()
    
    def _setup_network_config(self):
        """Setup network configuration"""
        try:
            # Try to get local IP by connecting to Google's DNS
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            self.local_ip = s.getsockname()[0]
            s.close()
        except Exception:
            try:
                # Fallback to hostname resolution
                self.local_ip = socket.gethostbyname(socket.gethostname())
            except Exception:
                self.local_ip = "127.0.0.1"
        
        # Server settings
        self.server_host = "0.0.0.0"
        self.server_port = 8080
        self.server_debug = self.environment == Environment.DEVELOPMENT
    
    def _setup_logging(self):
        """Setup logging configuration"""
        # Create main logger
        self.logger = logging.getLogger('itsearch')
        self.logger.setLevel(getattr(logging, self.logging.level.upper(), logging.INFO))
        
        # Create formatter
        formatter = logging.Formatter(
            self.logging.format,
            datefmt=self.logging.date_format
        )
        
        # Add file handler
        log_file = self.log_dir / "itsearch.log"
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=self.logging.max_size,
            backupCount=self.logging.backup_count,
            encoding='utf-8'
        )
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
        
        # Add console handler for development
        if self.environment == Environment.DEVELOPMENT:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)
        
        # Create error logger
        self.error_logger = logging.getLogger('errors')
        self.error_logger.setLevel(logging.ERROR)
        error_file = self.log_dir / "error.log"
        error_handler = RotatingFileHandler(
            error_file,
            maxBytes=self.logging.max_size,
            backupCount=self.logging.backup_count,
            encoding='utf-8'
        )
        error_handler.setFormatter(formatter)
        self.error_logger.addHandler(error_handler)
    
    def get_asset_path(self, relative_path: str) -> str:
        """Get absolute path to resource, works for dev and for PyInstaller"""
        if hasattr(sys, '_MEIPASS'):
            # PyInstaller creates a temp folder and stores path in _MEIPASS
            base_path = Path(sys._MEIPASS)
        else:
            base_path = self.base_dir
            
        return str(base_path / relative_path)
    
    def load_ui_settings(self) -> Dict[str, Any]:
        """Load UI settings from file"""
        settings_file = self.base_dir / "ui_settings.json"
        if settings_file.exists():
            try:
                with open(settings_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                self.logger.error(f"Error loading UI settings: {e}")
        return {}
    
    def save_ui_settings(self, settings: Dict[str, Any]) -> bool:
        """Save UI settings to file"""
        try:
            settings_file = self.base_dir / "ui_settings.json"
            with open(settings_file, 'w', encoding='utf-8') as f:
                json.dump(settings, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            self.logger.error(f"Error saving UI settings: {e}")
            return False

# Global configuration instance
config = AppConfig()

# Convenience functions
def log_exceptions(logger: logging.Logger) -> Callable[[F], F]:
    """Decorator to log exceptions"""
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            try:
                return func(*args, **kwargs)
            except Exception as e:
                logger.error(f"Exception in {func.__name__}: {e}", exc_info=True)
                raise
        return cast(F, wrapper)
    return decorator

def with_retry(
    max_retries: int = 3, 
    backoff_factor: float = 0.3,
    exceptions: Tuple[Type[Exception], ...] = (Exception,)
    ) -> Callable[[F], F]:
    """Decorator to retry function calls on failure"""
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception = None
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt < max_retries - 1:
                        time.sleep(backoff_factor * (2 ** attempt))
                    else:
                        raise last_exception
            return None
        return cast(F, wrapper)
    return decorator

def get_network_info() -> Dict[str, str]:
    """Get network information"""
    return {
        'local_ip': config.local_ip,
        'hostname': socket.gethostname(),
        'server_host': config.server_host,
        'server_port': str(config.server_port)
    }

def log_security_event(
    event_type: str, 
    username: str, 
    details: Optional[Dict[str, Any]] = None, 
    ip_address: str = "", 
    user_agent: str = ""
) -> None:
    """Log security-related events"""
    log_data = {
        'event_type': event_type,
        'username': username,
        'ip_address': ip_address,
        'user_agent': user_agent,
        'timestamp': datetime.now().isoformat()
    }
    if details:
        log_data['details'] = details
    
    config.logger.audit(f"Security event: {json.dumps(log_data, ensure_ascii=False)}")

# Export commonly used values
DB_NAME = config.database.path
LOG_DIR = config.log_dir
LOG_FILE = str(config.log_dir / "itsearch.log")
ERROR_LOG = str(config.log_dir / "error.log")
logger = config.logger 