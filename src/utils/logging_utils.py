"""
Logging utilities

This module provides logging utilities and helper functions.
"""

import logging
import os
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime

def setup_logging() -> Dict[str, logging.Logger]:
    """
    Setup comprehensive logging system
    
    Returns:
        Dictionary of configured loggers
    """
    # Create log directory
    log_dir = Path("LOG")
    log_dir.mkdir(exist_ok=True)
    
    # Configure loggers
    loggers = {}
    
    # Main application logger
    app_logger = logging.getLogger('itsearch')
    app_logger.setLevel(logging.INFO)
    
    # Error logger
    error_logger = logging.getLogger('errors')
    error_logger.setLevel(logging.ERROR)
    
    # User actions logger
    user_logger = logging.getLogger('user_actions')
    user_logger.setLevel(logging.INFO)
    
    # Database logger
    db_logger = logging.getLogger('database')
    db_logger.setLevel(logging.INFO)
    
    # Room entry logger
    room_logger = logging.getLogger('room_entry')
    room_logger.setLevel(logging.INFO)
    
    # Create formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    # Add file handlers
    file_handler = logging.FileHandler(log_dir / 'itsearch.log', encoding='utf-8')
    file_handler.setFormatter(formatter)
    
    error_handler = logging.FileHandler(log_dir / 'error.log', encoding='utf-8')
    error_handler.setFormatter(formatter)
    error_handler.setLevel(logging.ERROR)
    
    # Add console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    
    # Add handlers to loggers
    for logger_name, logger_obj in [
        ('itsearch', app_logger),
        ('errors', error_logger),
        ('user_actions', user_logger),
        ('database', db_logger),
        ('room_entry', room_logger)
    ]:
        # Remove any existing handlers
        for handler in logger_obj.handlers[:]:
            logger_obj.removeHandler(handler)
        
        # Add new handlers
        logger_obj.addHandler(file_handler)
        logger_obj.addHandler(error_handler)
        logger_obj.addHandler(console_handler)
        
        loggers[logger_name] = logger_obj
    
    return loggers

def log_error(error_type: str, message: str, exc_info: Optional[Exception] = None):
    """Log error with type and message"""
    error_logger = logging.getLogger('errors')
    error_logger.error(f"{error_type}: {message}", exc_info=exc_info)

def log_user_action(action: str, username: str, details: Optional[Dict[str, Any]] = None):
    """Log user action"""
    user_logger = logging.getLogger('user_actions')
    log_msg = f"User action: {action} - User: {username}"
    if details:
        log_msg += f" - Details: {details}"
    user_logger.info(log_msg)

def log_database_operation(operation: str, table: str, details: Optional[Dict[str, Any]] = None):
    """Log database operation"""
    db_logger = logging.getLogger('database')
    log_msg = f"Database operation: {operation} - Table: {table}"
    if details:
        log_msg += f" - Details: {details}"
    db_logger.info(log_msg)

def log_security_event(event_type: str, username: str, details: Optional[Dict[str, Any]] = None):
    """Log security event"""
    security_logger = logging.getLogger('security')
    log_msg = f"Security event: {event_type} - User: {username}"
    if details:
        log_msg += f" - Details: {details}"
    security_logger.warning(log_msg)

def log_room_operation(operation: str, room_number: str, details: Optional[Dict[str, Any]] = None):
    """Log room-related operation"""
    room_logger = logging.getLogger('room_entry')
    log_msg = f"Room operation: {operation} - Room: {room_number}"
    if details:
        log_msg += f" - Details: {details}"
    room_logger.info(log_msg) 