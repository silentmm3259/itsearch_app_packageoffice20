#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
New Authentication System Test

This script tests the new authentication system using AuthAdapter.
"""

import sys
import os
from auth_adapter import AuthAdapter, UserRole

def print_help():
    """Print help message"""
    print("New Authentication System Test (AuthAdapter)")
    print("Usage:")
    print("  python test_new_auth.py create <admin_username> <admin_password> <username> <password> [--admin]")
    print("  python test_new_auth.py login <username> <password>")
    print("  python test_new_auth.py list <admin_username> <admin_password>")
    print("  python test_new_auth.py help")
    print("\nOptions:")
    print("  --admin       Create user with admin privileges")
    print("  help         Show this help message")

def test_create_user(admin_username, admin_password, username, password, is_admin=False):
    """Test user creation"""
    print(f"Creating user: {username}")
    try:
        auth = AuthAdapter("db/auth_system.db")
        
        # Create the user
        result = auth.create_user(
            current_username=admin_username,
            current_password=admin_password,
            new_username=username,
            new_password=password,
            is_admin=is_admin
        )
        
        if result['success']:
            print(f"✅ {result['message']}")
            return True
        else:
            print(f"❌ {result['message']}")
            return False
            
    except Exception as e:
        print(f"❌ Error creating user: {e}")
        return False

def test_login(username, password):
    """Test user login"""
    print(f"\nTesting login for: {username}")
    
    try:
        auth = AuthAdapter("db/auth_system.db")
        result = auth.login(username, password)
        
        if result['success']:
            print(f"✅ Login successful!")
            print(f"   Username: {result['username']}")
            print(f"   Role: {result['role']}")
            print(f"   Is Admin: {result['is_admin']}")
            return True
        else:
            print(f"❌ Login failed: {result.get('message', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ Error during login: {str(e)}")
        return False

def list_users(admin_username, admin_password):
    """List all users (admin only)"""
    print("\nListing all users:")
    
    try:
        auth = AuthAdapter("db/auth_system.db")
        
        # First login as admin
        login_result = auth.login(admin_username, admin_password)
        if not login_result['success']:
            print("❌ Admin authentication failed")
            return False
            
        # Get all users
        result = auth.list_users(admin_username, admin_password)
        
        if result['success']:
            users = result['users']
            if not users:
                print("No users found")
                return True
                
            print(f"{'ID':<5} {'Username':<20} {'Role':<10} {'Status':<10} {'Last Login':<20}")
            print("-" * 65)
            
            for user in users:
                status = "Active" if user.get('is_active', 1) else "Inactive"
                last_login = user.get('last_login', 'Never')
                print(f"{user['id']:<5} {user['username']:<20} {user['role']:<10} {status:<10} {str(last_login):<20}")
                
            return True
        else:
            print(f"❌ {result.get('message', 'Failed to list users')}")
            return False
            
    except Exception as e:
        print(f"❌ Error listing users: {str(e)}")
        return False

def change_password(username, current_password, new_password):
    """Test changing password"""
    print(f"\nChanging password for: {username}")
    
    try:
        auth = AuthAdapter("db/auth_system.db")
        result = auth.change_password(username, current_password, new_password)
        
        if result['success']:
            print(f"✅ {result['message']}")
            return True
        else:
            print(f"❌ {result['message']}")
            return False
            
    except Exception as e:
        print(f"❌ Error changing password: {str(e)}")
        return False

def main():
    """Main function"""
    if len(sys.argv) < 2:
        print_help()
        return

    command = sys.argv[1].lower()

    if command == "help":
        print_help()
        
    elif command == "create":
        if len(sys.argv) < 6:
            print("Error: Missing required arguments")
            print_help()
            return
        
        admin_username = sys.argv[2]
        admin_password = sys.argv[3]
        username = sys.argv[4]
        password = sys.argv[5]
        
        # Check for admin flag
        is_admin = "--admin" in sys.argv[6:]
        
        test_create_user(admin_username, admin_password, username, password, is_admin)
    
    elif command == "login":
        if len(sys.argv) < 4:
            print("Error: Missing username or password")
            print_help()
            return
        
        username = sys.argv[2]
        password = sys.argv[3]
        
        test_login(username, password)
    
    elif command == "list":
        if len(sys.argv) < 4:
            print("Error: Missing admin credentials")
            print_help()
            return
            
        admin_username = sys.argv[2]
        admin_password = sys.argv[3]
        
        list_users(admin_username, admin_password)
        
    elif command == "changepass":
        if len(sys.argv) < 5:
            print("Error: Missing required arguments")
            print("Usage: python test_new_auth.py changepass <username> <current_password> <new_password>")
            return
            
        username = sys.argv[2]
        current_password = sys.argv[3]
        new_password = sys.argv[4]
        
        change_password(username, current_password, new_password)
    
    else:
        print(f"Error: Unknown command '{command}'")
        print_help()

if __name__ == "__main__":
    # Ensure the db directory exists
    os.makedirs('db', exist_ok=True)
    
    # Run the main function
    main()
