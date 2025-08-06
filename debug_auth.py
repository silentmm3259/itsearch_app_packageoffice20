#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Authentication Debugger

This script helps debug authentication issues by examining the password hashing
and verification process in detail.
"""

import sqlite3
import hashlib
import binascii
import os

def get_connection():
    """Get a database connection"""
    return sqlite3.connect('db/encrypted_data_center.db')

def hash_password_direct(password: str, salt_hex: str = None) -> tuple:
    """Hash a password with a salt using direct Python implementation"""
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

def verify_password_direct(stored_hash: str, salt_hex: str, password: str) -> bool:
    """Verify a password against a stored hash and salt"""
    key_hex, _ = hash_password_direct(password, salt_hex)
    return key_hex == stored_hash

def debug_admin_auth():
    """Debug admin authentication"""
    print("Authentication Debugger")
    print("=" * 50)
    
    try:
        # Get admin user from database
        conn = get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, username, password_hash, salt, role, is_active, 
                   failed_attempts, locked_until, last_login
            FROM secure_users 
            WHERE username = 'admin'
        """)
        
        admin = cursor.fetchone()
        if not admin:
            print("ERROR: Admin user not found in database!")
            return
            
        admin_data = {
            'id': admin[0],
            'username': admin[1],
            'password_hash': admin[2],
            'salt': admin[3],
            'role': admin[4],
            'is_active': bool(admin[5]),
            'failed_attempts': admin[6],
            'locked_until': admin[7],
            'last_login': admin[8]
        }
        
        print("\nAdmin User Data from Database:")
        print("-" * 50)
        for key, value in admin_data.items():
            print(f"{key:>16}: {value}")
        
        # Test password verification
        print("\nPassword Verification Test:")
        print("-" * 50)
        
        if not admin_data['salt'] or not admin_data['password_hash']:
            print("ERROR: Missing salt or password hash!")
            return
            
        # Test with the known password
        test_password = "Admin@123"
        print(f"Testing with password: {test_password}")
        
        # Show the stored values
        print(f"\nStored Hash: {admin_data['password_hash']}")
        print(f"Stored Salt: {admin_data['salt']}")
        
        # Generate a new hash with the same salt
        print("\nGenerating new hash with same salt...")
        new_hash, _ = hash_password_direct(test_password, admin_data['salt'])
        print(f"Generated Hash: {new_hash}")
        
        # Compare hashes
        if new_hash == admin_data['password_hash']:
            print("\nSUCCESS: Generated hash matches stored hash!")
        else:
            print("\nFAIL: Generated hash does NOT match stored hash!")
            
            # Try with different encoding
            print("\nTroubleshooting:")
            print("1. Checking salt format...")
            try:
                salt_bytes = bytes.fromhex(admin_data['salt'])
                print(f"   - Salt is valid hex, length: {len(salt_bytes)} bytes")
            except ValueError:
                print(f"   - ERROR: Salt is not valid hex: {admin_data['salt']}")
            
            print("\n2. Checking hash format...")
            try:
                hash_bytes = bytes.fromhex(admin_data['password_hash'])
                print(f"   - Hash is valid hex, length: {len(hash_bytes)} bytes")
            except ValueError:
                print(f"   - ERROR: Hash is not valid hex: {admin_data['password_hash']}")
            
            print("\n3. Try rehashing with the stored salt...")
            try:
                # Try with the exact salt bytes
                salt_bytes = bytes.fromhex(admin_data['salt'])
                key = hashlib.pbkdf2_hmac(
                    'sha256',
                    test_password.encode('utf-8'),
                    salt_bytes,
                    100000
                )
                rehashed = key.hex()
                print(f"   - Rehashed: {rehashed}")
                print(f"   - Matches stored: {'YES' if rehashed == admin_data['password_hash'] else 'NO'}")
            except Exception as e:
                print(f"   - Error during rehashing: {e}")
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    debug_admin_auth()
