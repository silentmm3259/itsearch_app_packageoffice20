#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reset Admin Password

This script resets the admin password to a known value.
"""

import sqlite3
import hashlib
import os
import binascii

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

def reset_admin_password():
    """Reset the admin password to a known value"""
    new_password = "Admin@123"  # Default strong password
    
    try:
        conn = sqlite3.connect('db/encrypted_data_center.db')
        cursor = conn.cursor()
        
        # Get current admin user
        cursor.execute("SELECT id, salt FROM secure_users WHERE username = ?", ('admin',))
        admin = cursor.fetchone()
        
        if not admin:
            print("Admin user not found! Creating one...")
            # Create admin user if it doesn't exist
            password_hash, salt = hash_password(new_password)
            cursor.execute("""
                INSERT INTO secure_users 
                (username, password_hash, salt, role, is_active, created_at)
                VALUES (?, ?, ?, ?, 1, CURRENT_TIMESTAMP)
            """, ('admin', password_hash, salt, 'admin'))
        else:
            # Update existing admin password
            password_hash, salt = hash_password(new_password, admin[1] if admin[1] else None)
            cursor.execute("""
                UPDATE secure_users 
                SET password_hash = ?, 
                    salt = ?,
                    failed_attempts = 0,
                    locked_until = NULL,
                    password_changed = 1
                WHERE username = ?
            """, (password_hash, salt, 'admin'))
        
        conn.commit()
        print(f"Admin password has been reset to: {new_password}")
        print("Please change this password after logging in!")
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    print("Admin Password Reset Tool")
    print("=" * 50)
    reset_admin_password()
