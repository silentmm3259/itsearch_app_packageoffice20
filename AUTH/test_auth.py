#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Authentication System Test

This script tests the new authentication system.
"""

import sys
import os
import sqlite3
from new_auth_system import AuthSystem, UserRole
from auth import auth_system, AuthError, InvalidCredentials, AccountLocked

def print_help():
    """Print help message"""
    print("New Authentication System Test")
    print("Usage:")
    print("  python test_auth.py create <admin_username> <admin_password> <username> <password> [--role=<role>]")
    print("  python test_auth.py login <username> <password>")
    print("  python test_auth.py list <admin_username> <admin_password>")
    print("  python test_auth.py help")
    print("\nOptions:")
    print("  --role=<role>  User role (ADMIN, GUEST). Default: GUEST")
    print("  help          Show this help message")

def test_create_user(admin_username, admin_password, username, password, **kwargs):
    """Test user creation"""
    print(f"Creating user: {username}")
    try:
        auth = AuthSystem()
        admin = auth.authenticate(admin_username, admin_password)
        
        # Check if admin is authenticated and has root role
        if not admin:
            print("❌ Admin authentication failed")
            return False
            
        # Handle both string and enum role values
        admin_role = admin['role']
        if hasattr(admin_role, 'value'):  # If it's an enum
            admin_role = admin_role.value
            
        if admin_role != 'root':
            print("❌ Insufficient privileges - root access required")
            return False
        
        # Convert role string to UserRole enum if provided
        role = kwargs.pop('role', 'GUEST').upper()
        try:
            role_enum = UserRole[role]
        except KeyError:
            print(f"❌ Invalid role. Valid roles are: {[e.name for e in UserRole]}")
            return False
        
        # Create the user
        success = auth.create_user(admin, username, password, role=role_enum)
        
        if success:
            print(f"✅ User created successfully!")
            
            # Fetch the created user's details
            with auth._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                SELECT id, username, role, is_active FROM users WHERE username = ?
                ''', (username,))
                user = cursor.fetchone()
                
                if user:
                    print(f"   ID: {user[0]}")
                    print(f"   Username: {user[1]}")
                    print(f"   Role: {user[2]}")
                    print(f"   Status: {'Active' if user[3] else 'Inactive'}")
                else:
                    print("   Note: Could not fetch user details")
            return True
        else:
            print("❌ Failed to create user")
            return False
    except Exception as e:
        print(f"❌ Error creating user: {e}")
        return False

def test_login(username, password):
    """Test user login"""
    print(f"\nTesting login for: {username}")
    
    auth = AuthSystem()
    
    try:
        user = auth.authenticate(username, password)
        if user:
            print(f"✅ Login successful!")
            print(f"   Username: {user['username']}")
            print(f"   Role: {user['role'].value}")
            print(f"   Last login: {user.get('last_login', 'Never')}")
            print(f"   Failed attempts: {user.get('failed_attempts', 0)}")
            print(f"   Locked: {user.get('is_locked', False)}")
            print(f"   Active: {user.get('is_active', True)}")
            return True
        else:
            print("❌ Login failed: Invalid username or password")
            return False
    except Exception as e:
        print(f"❌ Error during login: {str(e)}")
        return False

def list_users(admin_username, admin_password):
    """List all users (admin only)"""
    print("\nListing all users:")
    
    auth = AuthSystem()
    
    # Authenticate as admin
    admin = auth.authenticate(admin_username, admin_password)
    if not admin or admin['role'] != UserRole.ROOT:
        print("❌ Admin authentication failed or insufficient privileges")
        return False
    
    try:
        users = auth.get_all_users(admin)
        if not users:
            print("No users found")
            return True
            
        print(f"{'Username':<20} {'Role':<10} {'Status':<10} {'Last Login':<20}")
        print("-" * 65)
        
        for user in users:
            status = "Active" if user.get('is_active', True) else "Inactive"
            last_login = user.get('last_login', 'Never')
            print(f"{user['username']:<20} {user['role'].value:<10} {status:<10} {str(last_login):<20}")
            
        return True
    except Exception as e:
        print(f"❌ Error listing users: {str(e)}")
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
        
        # Parse additional arguments
        kwargs = {}
        for arg in sys.argv[6:]:
            if arg.startswith("--role="):
                kwargs['role'] = arg.split('=')[1].upper()
        
        test_create_user(admin_username, admin_password, username, password, **kwargs)
    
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
    
    else:
        print(f"Error: Unknown command '{command}'")
        print_help()

if __name__ == "__main__":
    # Ensure the db directory exists
    os.makedirs('db', exist_ok=True)
    
    # Run the main function
    main()
