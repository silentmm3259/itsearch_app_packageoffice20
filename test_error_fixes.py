#!/usr/bin/env python3
"""
Test script to verify error fixes in the application
"""

import sqlite3
import os
import sys

def test_database_migration():
    """Test if patch_panel column exists in rooms table"""
    print("Testing database migration...")
    
    try:
        # Connect to database
        db_path = "db/encrypted_data_center.db"
        if not os.path.exists(db_path):
            print(f"Database not found at {db_path}")
            return False
            
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if patch_panel column exists
        cursor.execute("PRAGMA table_info(rooms)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'patch_panel' in columns:
            print("✓ patch_panel column exists in rooms table")
            return True
        else:
            print("✗ patch_panel column missing from rooms table")
            print(f"Available columns: {columns}")
            return False
            
    except Exception as e:
        print(f"✗ Database test failed: {e}")
        return False
    finally:
        if 'conn' in locals():
            conn.close()

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    
    try:
        import room_entry
        print("✓ room_entry module imported successfully")
        
        import dc_entry
        print("✓ dc_entry module imported successfully")
        
        import ip_range_entry
        print("✓ ip_range_entry module imported successfully")
        
        import utils
        print("✓ utils module imported successfully")
        
        return True
        
    except Exception as e:
        print(f"✗ Import test failed: {e}")
        return False

def test_logging_setup():
    """Test if logging system is properly configured"""
    print("Testing logging setup...")
    
    try:
        from utils import setup_logging
        
        loggers = setup_logging()
        
        if 'room_entry' in loggers and 'errors' in loggers:
            print("✓ Logging system configured successfully")
            return True
        else:
            print("✗ Logging system not properly configured")
            return False
            
    except Exception as e:
        print(f"✗ Logging test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 50)
    print("ERROR FIXES VERIFICATION TEST")
    print("=" * 50)
    
    tests = [
        ("Database Migration", test_database_migration),
        ("Module Imports", test_imports),
        ("Logging Setup", test_logging_setup),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        print("-" * 30)
        if test_func():
            passed += 1
        print()
    
    print("=" * 50)
    print(f"RESULTS: {passed}/{total} tests passed")
    
    if passed == total:
        print("✓ All tests passed! Error fixes are working correctly.")
        return True
    else:
        print("✗ Some tests failed. Please check the issues above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 