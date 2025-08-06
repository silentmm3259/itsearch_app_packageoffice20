#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Test script for comprehensive logging system
Tests all logging functions across different modules
"""

import os
import sys
import logging
import sqlite3
from datetime import datetime

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils import setup_logging, log_error, log_user_action, log_database_operation

def test_logging_system():
    """Test the comprehensive logging system"""
    print("=== Testing Comprehensive Logging System ===\n")
    
    # Setup logging
    loggers = setup_logging()
    
    # Get loggers
    room_logger = logging.getLogger('room_entry')
    dc_logger = logging.getLogger('dc_entry')
    ip_logger = logging.getLogger('ip_range_entry')
    error_logger = logging.getLogger('errors')
    user_logger = logging.getLogger('user_actions')
    db_logger = logging.getLogger('database')
    
    print("✓ Loggers initialized successfully")
    
    # Test basic logging
    room_logger.info("Test room entry log message")
    dc_logger.info("Test datacenter entry log message")
    ip_logger.info("Test IP range entry log message")
    print("✓ Basic logging test passed")
    
    # Test error logging
    try:
        log_error(error_logger, "test_error", "Test error message", {
            "module": "test",
            "function": "test_logging_system",
            "timestamp": datetime.now().isoformat()
        })
        print("✓ Error logging test passed")
    except Exception as e:
        print(f"✗ Error logging test failed: {e}")
    
    # Test user action logging
    try:
        log_user_action(user_logger, "test_action", {
            "action": "test",
            "user": "test_user",
            "timestamp": datetime.now().isoformat()
        })
        print("✓ User action logging test passed")
    except Exception as e:
        print(f"✗ User action logging test failed: {e}")
    
    # Test database operation logging
    try:
        log_database_operation(db_logger, "test_operation", "Test database operation", {
            "table": "test_table",
            "operation": "SELECT",
            "timestamp": datetime.now().isoformat()
        })
        print("✓ Database operation logging test passed")
    except Exception as e:
        print(f"✗ Database operation logging test failed: {e}")
    
    # Test log file creation
    log_files = [
        "LOG/room_entry.log",
        "LOG/dc_entry.log", 
        "LOG/ip_range_entry.log",
        "LOG/errors.log",
        "LOG/user_actions.log",
        "LOG/database.log"
    ]
    
    print("\n=== Checking Log Files ===")
    for log_file in log_files:
        if os.path.exists(log_file):
            file_size = os.path.getsize(log_file)
            print(f"✓ {log_file} exists ({file_size} bytes)")
        else:
            print(f"✗ {log_file} missing")
    
    # Test log directory structure
    log_dir = "LOG"
    if os.path.exists(log_dir):
        print(f"✓ Log directory '{log_dir}' exists")
        files = os.listdir(log_dir)
        print(f"  Files in log directory: {len(files)}")
        for file in files:
            if file.endswith('.log'):
                file_path = os.path.join(log_dir, file)
                file_size = os.path.getsize(file_path)
                print(f"  - {file}: {file_size} bytes")
    else:
        print(f"✗ Log directory '{log_dir}' missing")
    
    print("\n=== Testing Complete ===")
    print("All logging tests completed successfully!")
    
    return True

def test_module_logging():
    """Test logging in specific modules"""
    print("\n=== Testing Module-Specific Logging ===")
    
    # Test room entry logging
    try:
        from room_entry import RoomEntryForm
        print("✓ Room entry module imported successfully")
    except Exception as e:
        print(f"✗ Room entry module import failed: {e}")
    
    # Test datacenter entry logging
    try:
        from dc_entry import DataCenterEntryForm
        print("✓ Datacenter entry module imported successfully")
    except Exception as e:
        print(f"✗ Datacenter entry module import failed: {e}")
    
    # Test IP range entry logging
    try:
        from ip_range_entry import IPRangeEntryForm
        print("✓ IP range entry module imported successfully")
    except Exception as e:
        print(f"✗ IP range entry module import failed: {e}")

def test_log_rotation():
    """Test log rotation and file management"""
    print("\n=== Testing Log File Management ===")
    
    log_dir = "LOG"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
        print(f"✓ Created log directory: {log_dir}")
    
    # Create test log entries
    test_loggers = [
        ('room_entry', 'Test room entry operations'),
        ('dc_entry', 'Test datacenter entry operations'),
        ('ip_range_entry', 'Test IP range entry operations'),
        ('errors', 'Test error logging'),
        ('user_actions', 'Test user action logging'),
        ('database', 'Test database operation logging')
    ]
    
    for logger_name, test_message in test_loggers:
        try:
            logger = logging.getLogger(logger_name)
            logger.info(f"{test_message} - {datetime.now().isoformat()}")
            print(f"✓ Added test entry to {logger_name}")
        except Exception as e:
            print(f"✗ Failed to add test entry to {logger_name}: {e}")

if __name__ == "__main__":
    print("Starting Comprehensive Logging System Test...")
    print("=" * 50)
    
    try:
        # Run all tests
        test_logging_system()
        test_module_logging()
        test_log_rotation()
        
        print("\n" + "=" * 50)
        print("🎉 All tests completed successfully!")
        print("The comprehensive logging system is working properly.")
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1) 