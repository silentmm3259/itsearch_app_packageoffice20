#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
from utils import setup_logging, get_logger, log_error, log_user_action, log_database_operation

def test_logging():
    """Test logging functionality with new LOG directory"""
    
    print("Testing logging system...")
    
    # Setup logging
    loggers = setup_logging()
    print(f"Log directory: {os.path.join(os.path.dirname(os.path.abspath(__file__)), 'LOG')}")
    
    # Get loggers
    dc_logger = get_logger('dc_entry')
    room_logger = get_logger('room_entry')
    error_logger = get_logger('errors')
    user_logger = get_logger('user_actions')
    db_logger = get_logger('database')
    
    # Test different types of logging
    print("Writing test log entries...")
    
    # Test info logging
    dc_logger.info("Test info message from DC Entry")
    room_logger.info("Test info message from Room Entry")
    
    # Test error logging
    try:
        raise ValueError("Test error for logging")
    except Exception as e:
        log_error(e, "test_logging", "errors")
    
    # Test user action logging
    log_user_action("test_action", "Testing user action logging", "test_user")
    
    # Test database operation logging
    log_database_operation("test_operation", "test_table", "Testing database logging")
    
    # Test direct logger usage
    error_logger.error("Test error message")
    user_logger.info("Test user action")
    db_logger.info("Test database operation")
    
    print("Logging test completed!")
    print("Check the LOG directory for log files:")
    
    log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "LOG")
    if os.path.exists(log_dir):
        files = os.listdir(log_dir)
        for file in files:
            if file.endswith('.log'):
                file_path = os.path.join(log_dir, file)
                size = os.path.getsize(file_path)
                print(f"  - {file}: {size} bytes")
    else:
        print("  LOG directory not found!")

if __name__ == "__main__":
    test_logging() 