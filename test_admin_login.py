#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Admin Login

This script tests the admin login functionality with the reset password.
"""

from auth import AuthSystem, InvalidCredentials, AccountLocked, AuthError

def test_admin_login():
    """Test admin login with the reset password"""
    print("Testing Admin Login")
    print("=" * 50)
    
    auth = AuthSystem()
    username = "admin"
    password = "Admin@123"  # The password we just reset to
    
    try:
        print(f"Attempting to login as {username}...")
        user = auth.authenticate(username, password)
        print("\nLogin SUCCESSFUL!")
        print("-" * 50)
        print(f"User ID: {user.get('id')}")
        print(f"Username: {user.get('username')}")
        print(f"Role: {user.get('role')}")
        print(f"Active: {bool(user.get('is_active', 0))}")
        print(f"Last Login: {user.get('last_login')}")
        return True
        
    except InvalidCredentials:
        print("\nERROR: Invalid username or password")
    except AccountLocked as e:
        print(f"\nERROR: Account is locked until {e.locked_until}")
    except AuthError as e:
        print(f"\nAUTHENTICATION ERROR: {e}")
    except Exception as e:
        print(f"\nUNEXPECTED ERROR: {e}")
    
    return False

if __name__ == "__main__":
    test_admin_login()
