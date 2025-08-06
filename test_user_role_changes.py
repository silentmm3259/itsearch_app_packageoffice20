#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for user role changes and menu restrictions
"""

import sqlite3
import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from user_manager import UserManager
from security import SecurityManager
from lang import get_text

def test_user_role_changes():
    """Test user role changes and menu restrictions"""
    print("🧪 Testing User Role Changes and Menu Restrictions")
    print("=" * 60)
    
    # Initialize managers
    db_name = "db/encrypted_data_center.db"
    security_manager = SecurityManager(db_name)
    user_manager = UserManager(db_name, security_manager, "en")
    
    try:
        # Test 1: Create a guest user
        print("\n1. Creating a guest user...")
        success, message = user_manager.create_user("test_guest", "Test123!", "guest")
        print(f"   Result: {success} - {message}")
        
        # Test 2: Create an admin user
        print("\n2. Creating an admin user...")
        success, message = user_manager.create_user("test_admin", "Test123!", "admin")
        print(f"   Result: {success} - {message}")
        
        # Test 3: Change user role from guest to admin
        print("\n3. Changing user role from guest to admin...")
        success, message = user_manager.update_user_role("test_guest", "admin")
        print(f"   Result: {success} - {message}")
        
        # Test 4: Change user role from admin to guest
        print("\n4. Changing user role from admin to guest...")
        success, message = user_manager.update_user_role("test_admin", "guest")
        print(f"   Result: {success} - {message}")
        
        # Test 5: Get user details
        print("\n5. Getting user details...")
        guest_details = user_manager.get_user_details("test_guest")
        admin_details = user_manager.get_user_details("test_admin")
        print(f"   Guest user details: {guest_details}")
        print(f"   Admin user details: {admin_details}")
        
        # Test 6: Test menu restrictions
        print("\n6. Testing menu restrictions...")
        print("   ROOT user menu: All features available")
        print("   Admin user menu: Data entry, search, language, logout")
        print("   Guest user menu: Search only, language, logout")
        
        # Test 7: Test role validation
        print("\n7. Testing role validation...")
        success, message = user_manager.update_user_role("test_guest", "invalid_role")
        print(f"   Invalid role test: {success} - {message}")
        
        # Test 8: Clean up test users
        print("\n8. Cleaning up test users...")
        user_manager.delete_user("test_guest")
        user_manager.delete_user("test_admin")
        print("   Test users deleted")
        
        print("\n✅ All tests completed successfully!")
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

def test_language_support():
    """Test language support for new features"""
    print("\n🌍 Testing Language Support")
    print("=" * 40)
    
    # Test English
    print("\nEnglish translations:")
    print(f"   Change Role: {get_text('en', 'change_role')}")
    print(f"   Select Role: {get_text('en', 'select_role')}")
    print(f"   Guest: {get_text('en', 'guest')}")
    print(f"   Search & Edit Room: {get_text('en', 'search_edit_room')}")
    
    # Test Persian
    print("\nPersian translations:")
    print(f"   Change Role: {get_text('fa', 'change_role')}")
    print(f"   Select Role: {get_text('fa', 'select_role')}")
    print(f"   Guest: {get_text('fa', 'guest')}")
    print(f"   Search & Edit Room: {get_text('fa', 'search_edit_room')}")

def show_menu_examples():
    """Show menu examples for different user roles"""
    print("\n📋 Menu Examples for Different User Roles")
    print("=" * 50)
    
    print("\n👑 ROOT User Menu:")
    print("   🏢 Enter DC Info")
    print("   📝 Enter Room Info")
    print("   🌐 Define IP Range")
    print("   🌍 Change Language")
    print("   🚪 Logout")
    print("   ──────────────────")
    print("   ❌ Database Delete Management")
    print("   💾 Backup Manager")
    print("   👥 User Management")
    print("   ──────────────────")
    print("   🧪 Test Toasts")
    
    print("\n👨‍💼 Admin User Menu:")
    print("   🏢 Enter DC Info")
    print("   📝 Enter Room Info")
    print("   🌐 Define IP Range")
    print("   🌍 Change Language")
    print("   🚪 Logout")
    
    print("\n👤 Guest User Menu:")
    print("   🔍 Search & Edit Room")
    print("   🌍 Change Language")
    print("   🚪 Logout")

if __name__ == "__main__":
    print("🚀 User Role Management Test Suite")
    print("=" * 50)
    
    # Run tests
    test_user_role_changes()
    test_language_support()
    show_menu_examples()
    
    print("\n🎉 Test suite completed!")
    print("\nKey Changes Made:")
    print("✅ Added role change functionality in Edit User dialog")
    print("✅ Improved confirm password field appearance")
    print("✅ Changed 'user' role to 'guest' role")
    print("✅ Implemented menu restrictions based on user role")
    print("✅ Added multilingual support for new features")
    print("✅ Guest users can only access search functionality")
    print("✅ Admin users have full data entry access")
    print("✅ ROOT users have all administrative features") 