#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Check Secure Users Table

This script checks the contents of the secure_users table in detail.
"""

import sqlite3
import sys

def main():
    """Main function to check secure_users table"""
    try:
        # Connect to the database
        conn = sqlite3.connect('db/encrypted_data_center.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Check if secure_users table exists
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='secure_users'
        """)
        
        if not cursor.fetchone():
            print("Error: secure_users table does not exist!")
            return
        
        # Get all columns in the table
        cursor.execute("PRAGMA table_info(secure_users)")
        columns = [col[1] for col in cursor.fetchall()]
        
        print("Columns in secure_users table:")
        print("-" * 80)
        for col in columns:
            print(f"- {col}")
        
        # Get all users
        print("\nUser records in secure_users table:")
        print("-" * 80)
        
        cursor.execute("SELECT * FROM secure_users")
        users = cursor.fetchall()
        
        if not users:
            print("No users found in secure_users table.")
            return
        
        for user in users:
            print(f"\nUser ID: {user['id']}")
            print(f"Username: {user['username']}")
            print(f"Role: {user.get('role', 'N/A')}")
            print(f"Active: {bool(user.get('is_active', 0))}")
            print(f"Password Changed: {bool(user.get('password_changed', 0))}")
            print(f"Failed Attempts: {user.get('failed_attempts', 0)}")
            print(f"Locked Until: {user.get('locked_until', 'Not locked')}")
            print(f"Created: {user.get('created_at', 'N/A')}")
            print(f"Last Login: {user.get('last_login', 'Never')}")
            if 'email' in user and user['email']:
                print(f"Email: {user['email']}")
            if 'full_name' in user and user['full_name']:
                print(f"Name: {user['full_name']}")
            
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
