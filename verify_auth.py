#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Verify Authentication

This script verifies the authentication system is working correctly.
"""

import sys
import sqlite3
from auth import AuthSystem, InvalidCredentials, AccountLocked, AuthError

def print_usage():
    """Print usage information"""
    print("Usage:")
    print("  python verify_auth.py check <username>")
    print("  python verify_auth.py test-login <username>")


def check_user(username: str) -> dict:
    """Check if a user exists and return their details"""
    auth = AuthSystem()
    try:
        with auth._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM secure_users WHERE username = ?", (username,))
            user = cursor.fetchone()
            if user:
                return dict(user)
            return None
    except Exception as e:
        print(f"Error checking user: {e}")
        return None


def test_login(username: str, password: str) -> bool:
    """Test login with the given credentials"""
    auth = AuthSystem()
    try:
        user = auth.authenticate(username, password)
        print(f"Login successful! User: {user['username']}, Role: {user.get('role', 'N/A')}")
        return True
    except InvalidCredentials:
        print("Error: Invalid username or password")
    except AccountLocked as e:
        print(f"Error: Account is locked until {e.locked_until}")
    except AuthError as e:
        print(f"Authentication error: {e}")
    except Exception as e:
        print(f"Unexpected error: {e}")
    return False


def main():
    """Main function"""
    if len(sys.argv) < 2:
        print_usage()
        return

    command = sys.argv[1].lower()

    if command == 'check':
        if len(sys.argv) < 3:
            print("Error: Username is required")
            print_usage()
            return
        
        username = sys.argv[2]
        user = check_user(username)
        if user:
            print(f"User found: {user['username']}")
            print(f"Role: {user.get('role', 'N/A')}")
            print(f"Active: {bool(user.get('is_active', 0))}")
            print(f"Failed attempts: {user.get('failed_attempts', 0)}")
            print(f"Locked until: {user.get('locked_until', 'Not locked')}")
        else:
            print(f"User '{username}' not found")
    
    elif command == 'test-login':
        if len(sys.argv) < 3:
            print("Error: Username is required")
            print_usage()
            return
        
        username = sys.argv[2]
        password = input(f"Enter password for {username}: ")
        test_login(username, password)
    
    else:
        print(f"Unknown command: {command}")
        print_usage()


if __name__ == "__main__":
    main()
