#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Authentication System Test

This script tests the authentication system.
"""

import sys
import os
from auth import auth_system, AuthError, InvalidCredentials, AccountLocked

def print_help():
    """Print help message"""
    print("""
Authentication System Test

Usage:
  test_auth.py create <username> <password> [--role=<role>] [--email=<email>] [--name=<name>]
  test_auth.py login <username> <password>
  test_auth.py help
""")

def test_create_user(username, password, **kwargs):
    """Test user creation"""
    print(f"Creating user: {username}")
    try:
        user = auth_system.create_user(username, password, **kwargs)
        print(f"User created successfully!")
        print(f"ID: {user['id']}")
        print(f"Username: {user['username']}")
        print(f"Role: {user.get('role', 'user')}")
        if 'email' in user:
            print(f"Email: {user['email']}")
        if 'full_name' in user:
            print(f"Name: {user['full_name']}")
        return True
    except AuthError as e:
        print(f"Error creating user: {e}")
        return False

def test_login(username, password=None):
    """Test user login"""
    if password is None:
        from getpass import getpass
        password = getpass(f"Enter password for {username}: ")
    
    print(f"Attempting to login as: {username}")
    try:
        user = auth_system.authenticate(username, password)
        print("Login successful!")
        print(f"Welcome, {user['username']} (Role: {user.get('role', 'user')})")
        if 'email' in user:
            print(f"Email: {user['email']}")
        if 'full_name' in user:
            print(f"Name: {user['full_name']}")
        return True
    except InvalidCredentials:
        print("Error: Invalid username or password")
    except AccountLocked as e:
        print(f"Error: Account is locked until {e.locked_until}")
    except AuthError as e:
        print(f"Authentication error: {e}")
    return False

def main():
    """Main function"""
    if len(sys.argv) < 2:
        print_help()
        return

    command = sys.argv[1].lower()

    if command == 'help':
        print_help()
    
    elif command == 'create':
        if len(sys.argv) < 4:
            print("Error: Missing required arguments")
            print_help()
            return
        
        username = sys.argv[2]
        password = sys.argv[3]
        
        # Parse additional arguments
        kwargs = {}
        for arg in sys.argv[4:]:
            if arg.startswith('--role='):
                kwargs['role'] = arg.split('=', 1)[1]
            elif arg.startswith('--email='):
                kwargs['email'] = arg.split('=', 1)[1]
            elif arg.startswith('--name='):
                kwargs['full_name'] = arg.split('=', 1)[1]
        
        test_create_user(username, password, **kwargs)
    
    elif command == 'login':
        if len(sys.argv) < 3:
            print("Error: Missing username")
            print_help()
            return
        
        username = sys.argv[2]
        password = sys.argv[3] if len(sys.argv) > 3 else None
        
        test_login(username, password)
    
    else:
        print(f"Error: Unknown command '{command}'")
        print_help()

if __name__ == "__main__":
# Ensure the db directory exists
os.makedirs('db', exist_ok=True)

# Run the main function
main()
