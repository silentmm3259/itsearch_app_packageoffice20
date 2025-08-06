#!/usr/bin/env python3
"""
Test script to debug photo display issue
"""

import sqlite3
import os
import sys

def check_database_structure():
    """Check the database structure and data"""
    print("Checking database structure...")
    
    try:
        # Connect to database
        db_path = "db/encrypted_data_center.db"
        if not os.path.exists(db_path):
            print(f"Database not found at {db_path}")
            return False
            
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check table structure
        cursor.execute("PRAGMA table_info(rooms)")
        columns = cursor.fetchall()
        
        print("Rooms table structure:")
        for col in columns:
            print(f"  {col[1]} ({col[2]})")
        
        # Check if patch_panel column exists
        column_names = [col[1] for col in columns]
        if 'patch_panel' in column_names:
            print("✓ patch_panel column exists")
        else:
            print("✗ patch_panel column missing")
            
        # Check sample data
        cursor.execute("SELECT * FROM rooms LIMIT 3")
        rows = cursor.fetchall()
        
        print(f"\nSample data ({len(rows)} rows):")
        for i, row in enumerate(rows):
            print(f"Row {i+1}: {row}")
            if len(row) >= 9:
                print(f"  Photo path (index 8): '{row[8]}'")
            else:
                print(f"  Row has only {len(row)} columns")
        
        return True
        
    except Exception as e:
        print(f"✗ Database check failed: {e}")
        return False
    finally:
        if 'conn' in locals():
            conn.close()

def check_photo_files():
    """Check if photo files exist"""
    print("\nChecking photo files...")
    
    try:
        photo_dir = "photos"
        if not os.path.exists(photo_dir):
            print(f"Photo directory not found: {photo_dir}")
            return False
            
        # List all photo files
        photo_files = []
        for file in os.listdir(photo_dir):
            if file.lower().endswith(('.jpg', '.jpeg', '.png', '.gif', '.bmp')):
                photo_files.append(file)
        
        print(f"Found {len(photo_files)} photo files:")
        for file in photo_files:
            full_path = os.path.join(photo_dir, file)
            exists = os.path.exists(full_path)
            print(f"  {file}: {'✓' if exists else '✗'}")
            
        return len(photo_files) > 0
        
    except Exception as e:
        print(f"✗ Photo check failed: {e}")
        return False

def test_table_indexes():
    """Test the table column indexes"""
    print("\nTesting table column indexes...")
    
    try:
        # Simulate the table structure
        columns = [
            ("ID", 50),
            ("Room Number", 100),
            ("Switch Number", 100),
            ("Port Number", 80),
            ("Data Center Number", 100),
            ("Corridor", 80),
            ("Floor", 80),
            ("Patch Panel", 120),
            ("Photo Path", 120),
        ]
        
        print("Column indexes:")
        for i, (name, width) in enumerate(columns):
            print(f"  {i}: {name}")
        
        # Test photo path index
        photo_index = 8
        print(f"\nPhoto path should be at index: {photo_index}")
        
        return True
        
    except Exception as e:
        print(f"✗ Index test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("PHOTO DISPLAY DEBUG TEST")
    print("=" * 60)
    
    tests = [
        ("Database Structure", check_database_structure),
        ("Photo Files", check_photo_files),
        ("Table Indexes", test_table_indexes),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        print("-" * 40)
        if test_func():
            passed += 1
        print()
    
    print("=" * 60)
    print(f"RESULTS: {passed}/{total} tests passed")
    
    if passed == total:
        print("✓ All tests passed! Database structure looks correct.")
        print("\nNext steps:")
        print("1. Run the application")
        print("2. Go to 'ENTER ROOM INFORMATION'")
        print("3. Click on a row in the table")
        print("4. Check the logs for debug information")
    else:
        print("✗ Some tests failed. Please check the issues above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 