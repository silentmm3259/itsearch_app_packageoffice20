import os
import logging
from logging.handlers import RotatingFileHandler
import sys

# Create a safe logger that won't crash the app if logging fails
class SafeLogger:
    def __init__(self, name, log_file):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.INFO)
        self.log_file = log_file
        self.setup_handlers()
        
    def setup_handlers(self):
        try:
            # Create log directory if it doesn't exist
            log_dir = os.path.dirname(self.log_file)
            if log_dir and not os.path.exists(log_dir):
                os.makedirs(log_dir, exist_ok=True)
                
            # Add file handler
            if not any(isinstance(h, RotatingFileHandler) for h in self.logger.handlers):
                file_handler = RotatingFileHandler(
                    self.log_file, 
                    maxBytes=1024*1024, 
                    backupCount=5, 
                    encoding='utf-8'
                )
                formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
                file_handler.setFormatter(formatter)
                self.logger.addHandler(file_handler)
                
            # Add console handler if not in production
            if not any(isinstance(h, logging.StreamHandler) for h in self.logger.handlers):
                console_handler = logging.StreamHandler(sys.stdout)
                console_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
                self.logger.addHandler(console_handler)
                
        except Exception as e:
            print(f"Warning: Could not set up file logging: {e}")
            # Fall back to console logging only
            if not any(isinstance(h, logging.StreamHandler) for h in self.logger.handlers):
                console_handler = logging.StreamHandler(sys.stdout)
                self.logger.addHandler(console_handler)
            self.logger.warning(f"Falling back to console logging: {e}")
    
    def __getattr__(self, name):
        return getattr(self.logger, name)

# Initialize secure logger
secure_logger = SafeLogger('secure_logger', 'LOG/secure.log').logger

# Initialize error logger
error_logger = SafeLogger('error_logger', 'LOG/error.log').logger

def log_security_event(event_type, username, details=None):
    """Log security-related events"""
    try:
        msg = f"{event_type} - user: {username} - details: {details}"
        secure_logger.info(msg)
    except Exception as e:
        print(f"Error logging security event: {e}")

def log_error(error_type, message, exc_info=None):
    """Log application errors"""
    try:
        error_logger.error(f"{error_type}: {message}", exc_info=exc_info)
    except Exception as e:
        print(f"Error logging error: {e}")

def log_failed_login(username, attempts, locked_until=None):
    """Log failed login attempts and account lockouts"""
    try:
        if locked_until:
            log_security_event(
                'account_locked', 
                username, 
                {'attempts': attempts, 'locked_until': locked_until}
            )
        else:
            log_security_event(
                'failed_login',
                username,
                {'attempts': attempts}
            )
    except Exception as e:
        print(f"Error logging failed login: {e}")