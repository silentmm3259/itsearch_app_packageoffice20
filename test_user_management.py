#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, messagebox
import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from user_manager import UserManager, UserManagementDialog, CreateUserDialog, EditUserDialog
from security import SecurityManager
import sqlite3
import logging

def test_user_management_system():
    """Test the complete user management system"""
    
    print("=== Testing User Management System ===")
    
    # Create root window
    root = tk.Tk()
    root.title("Test User Management System")
    root.geometry("1200x800")
    
    # Initialize security manager
    db_name = "db/encrypted_data_center.db"
    security_manager = SecurityManager(db_name)
    
    # Initialize user manager
    user_manager = UserManager(db_name, security_manager, "fa")
    
    print("✓ Security manager initialized")
    print("✓ User manager initialized")
    
    # Test 1: Get all users
    print("\n=== Test 1: Get All Users ===")
    users = user_manager.get_all_users()
    print(f"Found {len(users)} users:")
    for user in users:
        username, role, created_at, last_login, is_active = user
        print(f"  - {username} ({role}) - Status: {'Active' if is_active else 'Inactive'}")
    
    # Test 2: Create a test user
    print("\n=== Test 2: Create Test User ===")
    test_username = "test_user_123"
    test_password = "TestPass123"
    
    # Delete test user if exists
    try:
        user_manager.delete_user(test_username)
        print(f"Deleted existing test user: {test_username}")
    except:
        pass
    
    # Create new test user
    success, message = user_manager.create_user(test_username, test_password, "user")
    print(f"Create user result: {success} - {message}")
    
    if success:
        print("✓ Test user created successfully")
        
        # Test 3: Get user details
        print("\n=== Test 3: Get User Details ===")
        user_details = user_manager.get_user_details(test_username)
        if user_details:
            username, role, created_at, last_login, is_active = user_details
            print(f"User details: {username} ({role}) - Created: {created_at} - Active: {is_active}")
            print("✓ User details retrieved successfully")
        
        # Test 4: Update password
        print("\n=== Test 4: Update Password ===")
        new_password = "NewTestPass123"
        success, message = user_manager.update_user_password(test_username, new_password)
        print(f"Update password result: {success} - {message}")
        
        if success:
            print("✓ Password updated successfully")
        
        # Test 5: Toggle user status
        print("\n=== Test 5: Toggle User Status ===")
        success, message = user_manager.toggle_user_status(test_username)
        print(f"Toggle status result: {success} - {message}")
        
        if success:
            print("✓ User status toggled successfully")
        
        # Test 6: Unlock user (if locked)
        print("\n=== Test 6: Unlock User ===")
        success, message = user_manager.unlock_user(test_username)
        print(f"Unlock user result: {success} - {message}")
        
        if success:
            print("✓ User unlocked successfully")
        
        # Test 7: Get login attempts
        print("\n=== Test 7: Get Login Attempts ===")
        attempts, locked_until = user_manager.get_login_attempts(test_username)
        print(f"Login attempts: {attempts}, Locked until: {locked_until}")
        
        # Test 8: Delete test user
        print("\n=== Test 8: Delete Test User ===")
        success, message = user_manager.delete_user(test_username)
        print(f"Delete user result: {success} - {message}")
        
        if success:
            print("✓ Test user deleted successfully")
    
    # Test 9: Test invalid operations
    print("\n=== Test 9: Invalid Operations ===")
    
    # Try to create user with weak password
    success, message = user_manager.create_user("weak_user", "123", "user")
    print(f"Weak password test: {success} - {message}")
    
    # Try to create user with invalid username
    success, message = user_manager.create_user("a", "TestPass123", "user")
    print(f"Invalid username test: {success} - {message}")
    
    # Try to get details of non-existent user
    user_details = user_manager.get_user_details("non_existent_user")
    print(f"Non-existent user test: {user_details is None}")
    
    print("\n=== All Tests Completed ===")
    
    # Show success message
    messagebox.showinfo("Test Complete", "User management system tests completed successfully!")
    
    root.destroy()

def test_user_management_dialog():
    """Test the user management dialog"""
    
    print("=== Testing User Management Dialog ===")
    
    # Create root window
    root = tk.Tk()
    root.title("Test User Management Dialog")
    root.geometry("1000x700")
    
    # Initialize security manager
    db_name = "db/encrypted_data_center.db"
    security_manager = SecurityManager(db_name)
    
    # Show user management dialog
    dialog = UserManagementDialog(root, db_name, security_manager, "fa")
    
    print("✓ User management dialog opened")
    print("✓ Dialog is ready for testing")
    
    # Keep dialog open for manual testing
    root.mainloop()

if __name__ == "__main__":
    print("User Management System Test")
    print("1. Run automated tests")
    print("2. Open user management dialog")
    
    choice = input("Enter your choice (1 or 2): ")
    
    if choice == "1":
        test_user_management_system()
    elif choice == "2":
        test_user_management_dialog()
    else:
        print("Invalid choice. Running automated tests...")
        test_user_management_system() 