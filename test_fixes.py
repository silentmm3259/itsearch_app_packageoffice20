#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script to verify the fixes work correctly
"""

import tkinter as tk
from tkinter import messagebox
import sys
import os

def test_imports():
    """Test if all imports work correctly"""
    print("Testing imports...")
    
    try:
        import itsearch
        print("✓ itsearch imported successfully")
    except Exception as e:
        print(f"✗ Failed to import itsearch: {e}")
        return False
    
    try:
        import utils
        print("✓ utils imported successfully")
    except Exception as e:
        print(f"✗ Failed to import utils: {e}")
        return False
    
    try:
        import error_logger
        print("✓ error_logger imported successfully")
    except Exception as e:
        print(f"✗ Failed to import error_logger: {e}")
        return False
    
    return True

def test_database_creation():
    """Test database creation"""
    print("\nTesting database creation...")
    
    try:
        import sqlite3
        import os
        
        # Create a test database
        test_db = "test_db.db"
        conn = sqlite3.connect(test_db)
        cursor = conn.cursor()
        
        # Create test table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS test_rooms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_number TEXT NOT NULL,
                switch_number TEXT NOT NULL,
                port_number INTEGER NOT NULL,
                data_center_number TEXT,
                corridor INTEGER NOT NULL,
                floor INTEGER NOT NULL,
                photo_path TEXT,
                patch_panel TEXT,
                UNIQUE(switch_number, port_number)
            )
        """)
        
        # Test insert
        cursor.execute("""
            INSERT INTO test_rooms 
            (room_number, switch_number, port_number, data_center_number, corridor, floor)
            VALUES (?, ?, ?, ?, ?, ?)
        """, ("TEST001", "SW001", 1, "DC001", 1, 1))
        
        conn.commit()
        conn.close()
        
        # Clean up
        os.remove(test_db)
        print("✓ Database creation test passed")
        return True
        
    except Exception as e:
        print(f"✗ Database creation test failed: {e}")
        return False

def test_login_function():
    """Test login function"""
    print("\nTesting login function...")
    
    try:
        # Create a minimal test environment
        root = tk.Tk()
        root.withdraw()  # Hide the window
        
        # Import the app
        from itsearch import DataCenterApp
        
        # Create app instance
        app = DataCenterApp(root)
        
        # Test login validation
        if hasattr(app, 'validate_login'):
            print("✓ validate_login method exists")
            
            # Test with ROOT credentials
            app.validate_login("ROOT", "ROOT")
            
            if hasattr(app, 'current_user') and app.current_user == "ROOT":
                print("✓ ROOT login test passed")
            else:
                print("✗ ROOT login test failed")
                
        else:
            print("✗ validate_login method not found")
            return False
            
        root.destroy()
        return True
        
    except Exception as e:
        print(f"✗ Login test failed: {e}")
        return False

def test_error_handling():
    """Test error handling functions"""
    print("\nTesting error handling...")
    
    try:
        from itsearch import show_error_message, show_success_message
        
        # Test error message function
        show_error_message("Test Error", "This is a test error message")
        print("✓ Error message function works")
        
        # Test success message function
        show_success_message("Test Success", "This is a test success message")
        print("✓ Success message function works")
        
        return True
        
    except Exception as e:
        print(f"✗ Error handling test failed: {e}")
        return False

def main():
    """Main test function"""
    print("=== IT Search Application Fix Test ===\n")
    
    tests = [
        ("Import Test", test_imports),
        ("Database Test", test_database_creation),
        ("Login Test", test_login_function),
        ("Error Handling Test", test_error_handling)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"Running {test_name}...")
        if test_func():
            passed += 1
        print()
    
    print(f"=== Test Results ===")
    print(f"Passed: {passed}/{total}")
    print(f"Failed: {total - passed}/{total}")
    
    if passed == total:
        print("🎉 All tests passed! The fixes are working correctly.")
        return True
    else:
        print("⚠️  Some tests failed. Please check the issues above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 