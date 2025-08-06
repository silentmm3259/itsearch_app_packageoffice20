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

# ===== Basic Application Settings =====
# Get the directory where the script is located
BASE_DIR = Path(__file__).parent.absolute()
os.makedirs(BASE_DIR, exist_ok=True)

# ===== Database Configuration =====
DB_DIR = BASE_DIR / "db"
os.makedirs(DB_DIR, exist_ok=True)
DB_NAME = str(DB_DIR / "encrypted_data_center.db")
DB_BACKUP_DIR = DB_DIR / "backups"
os.makedirs(DB_BACKUP_DIR, exist_ok=True)

# ===== Logging Configuration =====
LOG_DIR = BASE_DIR / "logs"
os.makedirs(LOG_DIR, exist_ok=True)

# Log file settings
LOG_LEVEL_STR = os.environ.get("LOG_LEVEL", "INFO").upper()
LOG_LEVEL = getattr(logging, LOG_LEVEL_STR, logging.INFO)
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"
LOG_FILE = str(LOG_DIR / "itsearch.log")
LOG_MAX_SIZE = 10 * 1024 * 1024  # 10MB per file
LOG_BACKUP_COUNT = 5  # Keep 5 backup files

# Security settings
HASH_ITERATIONS = 100000  # Number of iterations for password hashing
SALT_LENGTH = 32  # Length of salt in bytes
MIN_PASSWORD_LENGTH = 8  # Minimum password length
REQUIRE_UPPERCASE = True  # Require at least one uppercase letter
REQUIRE_LOWERCASE = True  # Require at least one lowercase letter
REQUIRE_DIGITS = True  # Require at least one digit
REQUIRE_SPECIAL_CHARS = True  # Require at least one special character
PASSWORD_HISTORY_SIZE = 5  # Number of previous passwords to remember
MAX_LOGIN_ATTEMPTS = 5  # Maximum number of failed login attempts
LOCKOUT_MINUTES = 15  # Minutes to lock account after max attempts
SESSION_TIMEOUT_MINUTES = 30  # Session timeout in minutes

# Audit log settings
AUDIT_LOG_FILE = LOG_DIR / "audit.log"
AUDIT_LOG_FORMAT = "%(asctime)s - %(name)s - AUDIT - %(message)s"

# Error log settings
ERROR_LOG_FILE = LOG_DIR / "error.log"

# ===== Network Configuration =====
# Get local IP address
try:
    # Try to get local IP by connecting to Google's DNS
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    LOCAL_IP = s.getsockname()[0]
    s.close()
except Exception:
    try:
        # Fallback to hostname resolution
        LOCAL_IP = socket.gethostbyname(socket.gethostname())
    except Exception:
        LOCAL_IP = "127.0.0.1"

# Server settings (if running in server mode)
SERVER_HOST = "0.0.0.0"  # Bind to all network interfaces
SERVER_PORT = 8080
SERVER_DEBUG = False

# ===== Security Settings =====
# Password hashing
PASSWORD_SALT_LENGTH = 32
HASH_ITERATIONS = 100000
SESSION_TIMEOUT = 3600  # 1 hour
MAX_LOGIN_ATTEMPTS = 5
ACCOUNT_LOCKOUT_TIME = 900  # 15 minutes
DEFAULT_ADMIN_USERNAME = "ROOT"
DEFAULT_ADMIN_PASSWORD = "Root@1360"  # Will be changed on first run

# ===== Application Settings =====
APP_NAME = "IT Search Application"
APP_VERSION = "1.0.0"
DEFAULT_LANGUAGE = "fa"  # Default language (Farsi)
OFFLINE_MODE = False  # Will be set based on network availability

# ===== Paths =====
PHOTOS_DIR = BASE_DIR / "photos"
os.makedirs(PHOTOS_DIR, exist_ok=True)
TEMP_DIR = BASE_DIR / "temp"
os.makedirs(TEMP_DIR, exist_ok=True)

# ===== UI Settings =====
UI_SETTINGS_FILE = BASE_DIR / "ui_settings.json"
DEFAULT_UI_SETTINGS = {
    "theme": "light",
    "language": "fa",
    "font_size": 10,
    "window_size": [1024, 768]
}

def load_ui_settings() -> Dict[str, Any]:
    """Load UI settings from file or return defaults."""
    try:
        if UI_SETTINGS_FILE.exists():
            with open(UI_SETTINGS_FILE, 'r', encoding='utf-8') as f:
                settings = json.load(f)
                # Update default settings with any saved settings
                result = DEFAULT_UI_SETTINGS.copy()
                result.update(settings)
                return result
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.error(f"Error loading UI settings: {e}")
    return DEFAULT_UI_SETTINGS

def save_ui_settings(settings: Dict[str, Any]) -> bool:
    """Save UI settings to file."""
    try:
        with open(UI_SETTINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(settings, f, ensure_ascii=False, indent=4)
        return True
    except Exception as e:
        logger = logging.getLogger(__name__)
        logger.error(f"Error saving UI settings: {e}")
        return False

def setup_logging(logger_name: str, log_level: Optional[int] = None) -> logging.Logger:
    """
    Initialize logging with rotation, console output, and separate audit/error logs.

    Args:
        logger_name: Name of the logger
        log_level: Logging level (default: LOG_LEVEL)

    Returns:
        logging.Logger: Configured logger instance with audit capabilities
    """
    log_level = log_level or LOG_LEVEL

    # Create logger
    logger = logging.getLogger(logger_name)
    logger.setLevel(log_level)

    # Don't add handlers if they're already added
    if logger.handlers:
        return logger

    # Create formatters
    file_formatter = logging.Formatter(LOG_FORMAT, datefmt=LOG_DATE_FORMAT)
    console_formatter = logging.Formatter(
        "%(asctime)s - %(levelname)s - %(message)s",
        datefmt=LOG_DATE_FORMAT
    )
    audit_formatter = logging.Formatter(AUDIT_LOG_FORMAT, datefmt=LOG_DATE_FORMAT)

    # Create logs directory if it doesn't exist
    os.makedirs(LOG_DIR, exist_ok=True)

    # === Main Log File Handler ===
    log_file = LOG_DIR / f"{logger_name.lower()}.log"
    file_handler = RotatingFileHandler(
        log_file,
        maxBytes=LOG_MAX_SIZE,
        backupCount=LOG_BACKUP_COUNT,
        encoding='utf-8',
        delay=True  # Delay file opening until first write
    )
    file_handler.setFormatter(file_formatter)
    file_handler.setLevel(log_level)

    # === Audit Log Handler ===
    audit_handler = RotatingFileHandler(
        AUDIT_LOG_FILE,
        maxBytes=LOG_MAX_SIZE,
        backupCount=LOG_BACKUP_COUNT,
        encoding='utf-8',
        delay=True
    )
    audit_handler.setFormatter(audit_formatter)
    audit_handler.setLevel(AUDIT_LEVEL)

    # === Error Log Handler ===
    error_handler = RotatingFileHandler(
        ERROR_LOG_FILE,
        maxBytes=LOG_MAX_SIZE,
        backupCount=LOG_BACKUP_COUNT,
        encoding='utf-8',
        delay=True
    )
    error_handler.setFormatter(file_formatter)
    error_handler.setLevel(logging.ERROR)

    # === Console Handler ===
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(console_formatter)
    console_handler.setLevel(logging.WARNING)  # Only show warnings and above on console

    # Add all handlers to logger
    logger.addHandler(file_handler)
    logger.addHandler(audit_handler)
    logger.addHandler(error_handler)
    logger.addHandler(console_handler)

    # Prevent duplicate logs in case of multiple handlers
    logger.propagate = False

    return logger


def log_exceptions(logger: logging.Logger) -> Callable[[F], F]:
    """
    Decorator to log exceptions that occur in the decorated function.
    
    Args:
        logger: Logger instance to use for logging
        
    Returns:
        Decorated function with exception handling and logging
    """
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            try:
                return func(*args, **kwargs)
            except Exception as e:
                logger.error(
                    f"Exception in {func.__name__}: {str(e)}\n"
                    f"Args: {args}, Kwargs: {kwargs}\n"
                    f"Traceback: {traceback.format_exc()}",
                    exc_info=True
                )
                raise  # Re-raise the exception after logging
        return cast(F, wrapper)
    return decorator


def with_retry(
    max_retries: int = 3, 
    backoff_factor: float = 0.3,
    exceptions: Tuple[Type[Exception], ...] = (Exception,)
    ) -> Callable[[F], F]:
    """
    Decorator that implements retry logic with exponential backoff.
    
    Args:
        max_retries: Maximum number of retry attempts
        backoff_factor: Multiplier for exponential backoff
        exceptions: Tuple of exceptions to catch and retry on
        
    Returns:
        Decorated function with retry logic
    """
    def decorator(func: F) -> F:
        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            last_exception = None
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt < max_retries:
                        wait_time = backoff_factor * (2 ** attempt)  # Exponential backoff
                        time.sleep(wait_time)
                        continue
                    raise  # Re-raise the last exception if all retries fail
            raise last_exception  # This line is theoretically unreachable
        return cast(F, wrapper)
    return decorator

def get_network_info() -> Dict[str, str]:
    """Get network information for the current machine."""
    return {
        "hostname": socket.gethostname(),
        "ip_address": LOCAL_IP,
        "server_port": SERVER_PORT,
        "server_url": f"http://{LOCAL_IP}:{SERVER_PORT}"
    }

def log_security_event(event_type: str, username: str, details: Optional[Dict[str, Any]] = None, 
                     ip_address: str = "", user_agent: str = "") -> None:
    """
    Log a security-related event to the audit log.
    
    Args:
        event_type: Type of security event (e.g., 'login_success', 'login_failed', 'password_change')
        username: Username associated with the event
        details: Additional details about the event
        ip_address: IP address of the client
        user_agent: User agent string of the client
    """
    if details is None:
        details = {}
    
    # Add metadata to details
    details.update({
        'ip_address': ip_address,
        'user_agent': user_agent,
        'timestamp': datetime.utcnow().isoformat()
    })
    
    # Log using the audit level
    logger.audit(
        f"Security Event - {event_type}",
        extra={
            'username': username,
            'event_type': event_type,
            'details': json.dumps(details, ensure_ascii=False)
        }
    )

# Initialize default logger with audit capability
logger = setup_logging("config")

# Log application startup
try:
    import platform
    import getpass
    
    startup_info = {
        "app": "IT Search Application",
        "version": "1.0.0",  # TODO: Get from package version
        "python_version": platform.python_version(),
        "platform": platform.platform(),
        "user": getpass.getuser(),
        "working_dir": os.getcwd(),
        "pid": os.getpid(),
        "log_level": logging.getLevelName(LOG_LEVEL)
    }
    
    logger.info("Application starting up with configuration: %s", 
               json.dumps(startup_info, indent=2))
    logger.audit("Application started by %s on %s", 
                getpass.getuser(), 
                platform.node())
    
except Exception as e:
    logger.error("Error during startup logging: %s", str(e), exc_info=True)

# Check if running in offline mode
try:
    # Try to connect to a reliable server to check internet connectivity
    socket.create_connection(("www.google.com", 80), timeout=5)
    OFFLINE_MODE = False
except OSError:
    OFFLINE_MODE = True
    logger.warning("Running in offline mode - Internet connection not available")

# Load UI settings
UI_SETTINGS = load_ui_settings()