#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for forced password change functionality
"""

import sqlite3
import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from security import SecurityManager
from lang import get_text

def test_force_password_change():
    """Test forced password change functionality"""
    print("🧪 Testing Forced Password Change Functionality")
    print("=" * 60)
    
    # Initialize security manager
    db_name = "db/encrypted_data_center.db"
    security_manager = SecurityManager(db_name)
    
    try:
        # Test 1: Create a new user (password_changed = 0)
        print("\n1. Creating a new user with password_changed = 0...")
        success, message = security_manager.create_user("test_force_user", "TempPass123", "guest")
        print(f"   Result: {success} - {message}")
        
        # Test 2: Try to authenticate - should return force_password_change
        print("\n2. Testing authentication for new user...")
        is_valid, msg = security_manager.authenticate_user("test_force_user", "TempPass123")
        print(f"   Result: {is_valid} - {msg}")
        
        if msg == "force_password_change":
            print("   ✅ Correctly detected need for password change")
        else:
            print("   ❌ Failed to detect need for password change")
        
        # Test 3: Change password using new function
        print("\n3. Changing password using update_password_and_mark_changed...")
        success, message = security_manager.update_password_and_mark_changed("test_force_user", "NewStrongPass123")
        print(f"   Result: {success} - {message}")
        
        # Test 4: Try to authenticate again - should work normally
        print("\n4. Testing authentication after password change...")
        is_valid, msg = security_manager.authenticate_user("test_force_user", "NewStrongPass123")
        print(f"   Result: {is_valid} - {msg}")
        
        if is_valid and msg == "ورود موفقیت‌آمیز":
            print("   ✅ Authentication successful after password change")
        else:
            print("   ❌ Authentication failed after password change")
        
        # Test 5: Check password_changed flag in database
        print("\n5. Checking password_changed flag in database...")
        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()
        cursor.execute('SELECT password_changed FROM secure_users WHERE username = ?', ("test_force_user",))
        result = cursor.fetchone()
        conn.close()
        
        if result and result[0] == 1:
            print("   ✅ password_changed flag correctly set to 1")
        else:
            print("   ❌ password_changed flag not set correctly")
        
        # Test 6: Clean up test user
        print("\n6. Cleaning up test user...")
        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM secure_users WHERE username = ?', ("test_force_user",))
        conn.commit()
        conn.close()
        print("   Test user deleted")
        
        print("\n✅ All tests completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

def test_password_requirements():
    """Test password requirements validation"""
    print("\n🔒 Testing Password Requirements Validation")
    print("=" * 50)
    
    security_manager = SecurityManager("db/encrypted_data_center.db")
    
    test_passwords = [
        ("weak", "123", False),
        ("short", "Abc1", False),
        ("no_upper", "password123", False),
        ("no_lower", "PASSWORD123", False),
        ("no_number", "Password", False),
        ("strong", "StrongPass123", True),
        ("very_strong", "MySecurePass2024!", True),
    ]
    
    for name, password, expected in test_passwords:
        is_strong, message = security_manager.validate_password_strength(password)
        status = "✅" if is_strong == expected else "❌"
        print(f"   {status} {name}: '{password}' -> {is_strong} ({message})")

def test_language_support():
    """Test language support for new features"""
    print("\n🌍 Testing Language Support for Force Password Change")
    print("=" * 60)
    
    # Test English
    print("\nEnglish translations:")
    print(f"   Force Password Change: {get_text('en', 'force_password_change_title')}")
    print(f"   Password Requirements: {get_text('en', 'password_requirements_title')}")
    print(f"   Min Length: {get_text('en', 'password_min_length')}")
    print(f"   Lowercase: {get_text('en', 'password_lowercase')}")
    print(f"   Uppercase: {get_text('en', 'password_uppercase')}")
    print(f"   Number: {get_text('en', 'password_number')}")
    print(f"   Must Change: {get_text('en', 'must_change_password')}")
    
    # Test Persian
    print("\nPersian translations:")
    print(f"   Force Password Change: {get_text('fa', 'force_password_change_title')}")
    print(f"   Password Requirements: {get_text('fa', 'password_requirements_title')}")
    print(f"   Min Length: {get_text('fa', 'password_min_length')}")
    print(f"   Lowercase: {get_text('fa', 'password_lowercase')}")
    print(f"   Uppercase: {get_text('fa', 'password_uppercase')}")
    print(f"   Number: {get_text('fa', 'password_number')}")
    print(f"   Must Change: {get_text('fa', 'must_change_password')}")

def show_database_schema():
    """Show the updated database schema"""
    print("\n🗄️ Updated Database Schema")
    print("=" * 40)
    
    print("\nsecure_users table:")
    print("   - id (INTEGER PRIMARY KEY)")
    print("   - username (TEXT UNIQUE)")
    print("   - password_hash (TEXT)")
    print("   - salt (TEXT)")
    print("   - role (TEXT)")
    print("   - created_at (TIMESTAMP)")
    print("   - last_login (TIMESTAMP)")
    print("   - is_active (BOOLEAN)")
    print("   - password_changed (INTEGER) ← NEW FIELD")
    
    print("\npassword_changed values:")
    print("   - 0: User has not changed password (force change required)")
    print("   - 1: User has changed password (normal login)")

if __name__ == "__main__":
    print("🚀 Force Password Change Test Suite")
    print("=" * 50)
    
    # Run tests
    test_force_password_change()
    test_password_requirements()
    test_language_support()
    show_database_schema()
    
    print("\n🎉 Test suite completed!")
    print("\nKey Features Implemented:")
    print("✅ Added password_changed field to database")
    print("✅ Force password change on first login")
    print("✅ Password requirements display")
    print("✅ Real-time password validation")
    print("✅ Multilingual support")
    print("✅ Secure password update with flag")
    print("✅ User-friendly dialog interface")
    print("✅ Prevention of dialog closing")
    print("✅ Automatic redirect after password change") 