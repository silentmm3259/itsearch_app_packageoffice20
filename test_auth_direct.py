#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Direct Authentication Test

This script directly tests the authentication functionality.
"""

import sys
import sqlite3
import hashlib
import binascii
from datetime import datetime

def get_connection():
    """Get a database connection"""
    return sqlite3.connect('db/encrypted_data_center.db')

def hash_password(password: str, salt_hex: str = None) -> tuple:
    """Hash a password with a salt"""
    if salt_hex is None:
        salt = os.urandom(32)
    else:
        salt = bytes.fromhex(salt_hex)
    
    key = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt,
        100000  # 100k iterations
    )
    return key.hex(), salt.hex()

def verify_password(stored_hash: str, salt_hex: str, password: str) -> bool:
    """Verify a password against a stored hash and salt"""
    key_hex, _ = hash_password(password, salt_hex)
    return key_hex == stored_hash

def check_admin_credentials():
    """Check admin credentials directly"""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Get admin user
        cursor.execute("""
            SELECT id, username, password_hash, salt, role, is_active, 
                   failed_attempts, locked_until, last_login
            FROM secure_users 
            WHERE username = ?
        """, ('admin',))
        
        user = cursor.fetchone()
        if not user:
            print("Admin user not found!")
            return
            
        user_data = {
            'id': user[0],
            'username': user[1],
            'password_hash': user[2],
            'salt': user[3],
            'role': user[4],
            'is_active': bool(user[5]),
            'failed_attempts': user[6],
            'locked_until': user[7],
            'last_login': user[8]
        }
        
        print("\nAdmin User Details:")
        print("-" * 50)
        for key, value in user_data.items():
            print(f"{key:>16}: {value}")
            
        # Test password verification
        if user_data['salt'] and user_data['password_hash']:
            print("\nTesting password verification:")
            password = input("Enter password to test: ").strip()
            is_valid = verify_password(
                user_data['password_hash'],
                user_data['salt'],
                password
            )
            print(f"Password is {'VALID' if is_valid else 'INVALID'}")
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    print("Direct Authentication Test\n" + "=" * 50)
    check_admin_credentials()
