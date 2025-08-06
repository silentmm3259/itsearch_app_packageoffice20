#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Check Users Script

This script checks the contents of the secure_users table.
"""

import sqlite3
import sys

def main():
    """Main function to check users in the database"""
    try:
        # Connect to the database
        conn = sqlite3.connect('db/encrypted_data_center.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Get all users
        cursor.execute('SELECT * FROM secure_users')
        users = cursor.fetchall()
        
        if not users:
            print("No users found in secure_users table.")
            return
        
        print(f"Found {len(users)} users in secure_users table:")
        print("-" * 80)
        
        # Print each user's information
        for user in users:
            # Convert SQLite Row to dict for easier handling
            user_dict = dict(user)
            
            print(f"ID: {user_dict.get('id', 'N/A')}")
            print(f"Username: {user_dict.get('username', 'N/A')}")
            print(f"Role: {user_dict.get('role', 'N/A')}")
            print(f"Active: {bool(user_dict.get('is_active', 0))}")
            print(f"Password Changed: {bool(user_dict.get('password_changed', 0))}")
            print(f"Password Hash: {'*' * 20}")
            print(f"Salt: {'*' * 20}")  # Don't print actual salt
            print(f"Created: {user_dict.get('created_at', 'N/A')}")
            print(f"Last Login: {user_dict.get('last_login', 'Never')}")
            print(f"Failed Attempts: {user_dict.get('failed_attempts', 0)}")
            if 'email' in user_dict and user_dict['email']:
                print(f"Email: {user_dict['email']}")
            if 'full_name' in user_dict and user_dict['full_name']:
                print(f"Name: {user_dict['full_name']}")
            if 'locked_until' in user_dict and user_dict['locked_until']:
                print(f"Locked Until: {user_dict['locked_until']}")
            print("-" * 80)
            
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    main()
