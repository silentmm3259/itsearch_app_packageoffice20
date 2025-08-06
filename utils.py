from typing import Union
import logging
import os
import sys
from datetime import datetime
import traceback


def calculate_cidr(num_ips: int) -> Union[int, None]:
    """Calculate the appropriate CIDR based on number of IPs."""
    if num_ips <= 0:
        return None
    # Find the smallest power of 2 that can accommodate num_ips
    import math
    power = math.ceil(math.log2(num_ips))
    # Convert to CIDR (32 - power)
    cidr = 32 - power
    # Ensure CIDR is in valid range (e.g., 8 to 30 for practical use)
    if 8 <= cidr <= 30:
        return cidr
    return None


def download_sample_csv():
    """Placeholder for downloading sample CSV."""
    # Implement actual CSV download logic here
    pass

def setup_logging(log_dir=None):
    """
    Setup comprehensive logging for the entire application
    """
    if log_dir is None:
        # Use LOG folder in current project directory
        log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "LOG")
    
    # Create log directory if it doesn't exist
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
        print(f"Created log directory: {log_dir}")
    
    # Configure main application logging
    main_log_file = os.path.join(log_dir, "itsearch_main.log")
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(main_log_file, encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    # Create specific loggers for different modules
    loggers = {
        'dc_entry': os.path.join(log_dir, "dc_entry.log"),
        'room_entry': os.path.join(log_dir, "room_entry.log"),
        'ip_range_entry': os.path.join(log_dir, "ip_range_entry.log"),
        'database': os.path.join(log_dir, "database.log"),
        'errors': os.path.join(log_dir, "errors.log"),
        'user_actions': os.path.join(log_dir, "user_actions.log")
    }
    
    for logger_name, log_file in loggers.items():
        logger = logging.getLogger(logger_name)
        # Set level: errors logger should be ERROR, others INFO
        if logger_name == 'errors':
            logger.setLevel(logging.ERROR)
        else:
            logger.setLevel(logging.INFO)
        # Remove all previous handlers to prevent duplicates
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
        # Create file handler
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        # Set handler level
        if logger_name == 'errors':
            file_handler.setLevel(logging.ERROR)
        else:
            file_handler.setLevel(logging.INFO)
        # Create formatter
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
        file_handler.setFormatter(formatter)
        # Add handler to logger
        logger.addHandler(file_handler)
        # Prevent duplicate logs
        logger.propagate = False
    
    logging.info("Logging system initialized successfully")
    return loggers

def log_error(logger, error_type, message, details=None):
    """
    Log errors with detailed context and stack trace
    """
    try:
        if details is None:
            details = {}
        
        error_data = {
            "error_type": error_type,
            "message": message,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        
        logger.error(f"ERROR - Type: {error_type}, Message: {message}, Details: {details}")
        
    except Exception as e:
        # Fallback logging if main logging fails
        try:
            fallback_log = os.path.join(os.path.dirname(os.path.abspath(__file__)), "LOG", "error_fallback.log")
            with open(fallback_log, "a", encoding="utf-8") as f:
                f.write(f"{datetime.now()} - Logging error: {str(e)}\n")
        except:
            pass

def log_user_action(logger, action, details=None):
    """
    Log user actions for audit trail
    """
    try:
        if details is None:
            details = {}
        
        action_data = {
            "action": action,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info(f"USER ACTION - Action: {action}, Details: {details}")
        
    except Exception as e:
        log_error(logger, "logging_error", f"Failed to log user action: {str(e)}", {})

def log_database_operation(logger_name, operation, message, details=None):
    """
    Log database operations
    """
    try:
        if details is None:
            details = {}
        
        # Ensure logger_name is a string
        if not isinstance(logger_name, str):
            logger_name = "database"
        
        logger = logging.getLogger(logger_name)
        
        db_data = {
            "operation": operation,
            "message": message,
            "details": details,
            "timestamp": datetime.now().isoformat()
        }
        
        logger.info(f"DB OPERATION - Operation: {operation}, Message: {message}, Details: {details}")
        
    except Exception as e:
        # Use fallback logger if main logging fails
        try:
            fallback_log = os.path.join(os.path.dirname(os.path.abspath(__file__)), "LOG", "error_fallback.log")
            with open(fallback_log, "a", encoding="utf-8") as f:
                f.write(f"{datetime.now()} - Database logging error: {str(e)}\n")
        except:
            pass

def log_resource_usage(resource_type, details="", logger_name="main"):
    """
    Log resource usage and performance metrics
    """
    try:
        logger = logging.getLogger(logger_name)
        logger.info(f"RESOURCE USAGE - Type: {resource_type}, Details: {details}")
    except Exception as e:
        log_error(logger, "logging_error", f"Failed to log resource usage: {str(e)}", {"resource_type": resource_type, "details": details})

def get_logger(name):
    """
    Get a logger instance for a specific module
    """
    return logging.getLogger(name)

# Initialize logging when module is imported
loggers = setup_logging()


def log_and_messagebox(logger, msg_type, message, details=None, show_type='info'):
    """
    ثبت پیام در لاگ و نمایش آن با messagebox
    msg_type: 'info', 'error', 'warning'
    show_type: 'info', 'error', 'warning' (برای تعیین نوع messagebox)
    """
    import tkinter.messagebox as messagebox
    if details is None:
        details = {}
    if msg_type == 'error':
        logger.error(f"{message} | Details: {details}")
    elif msg_type == 'warning':
        logger.warning(f"{message} | Details: {details}")
    else:
        logger.info(f"{message} | Details: {details}")
    if show_type == 'error':
        messagebox.showerror("خطا", message)
    elif show_type == 'warning':
        messagebox.showwarning("هشدار", message)
    else:
        messagebox.showinfo("اطلاع", message)