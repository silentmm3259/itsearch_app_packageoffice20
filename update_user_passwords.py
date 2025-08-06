#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Update User Passwords Script

This script updates the passwords of existing users to use the new hashing mechanism.
"""

import sqlite3
import hashlib
import secrets
from getpass import getpass

# Configuration
DB_PATH = 'db/encrypted_data_center.db'
SALT_LENGTH = 32
HASH_ITERATIONS = 100000

def hash_password(password: str, salt: bytes = None) -> tuple[bytes, bytes]:
    """Hash a password with a salt"""
    if salt is None:
        salt = secrets.token_bytes(SALT_LENGTH)
    
    key = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt,
        HASH_ITERATIONS
    )
    return key, salt

def update_user_password(username: str, password: str) -> bool:
    """Update a user's password with the new hashing mechanism"""
    try:
        # Hash the new password
        password_hash, salt = hash_password(password)
        
        # Update the user in the database
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Check if the user exists
        cursor.execute("SELECT id FROM secure_users WHERE username = ?", (username,))
        user = cursor.fetchone()
        
        if not user:
            print(f"Error: User '{username}' not found.")
            return False
        
        # Update the password and reset failed attempts
        cursor.execute("""
        UPDATE secure_users 
        SET password_hash = ?, 
            salt = ?,
            password_changed = 1,
            failed_attempts = 0,
            locked_until = NULL
        WHERE username = ?
        """, (
            password_hash.hex(),  # Store as hex string
            salt.hex(),          # Store as hex string
            username
        ))
        
        conn.commit()
        conn.close()
        
        print(f"Password updated successfully for user: {username}")
        return True
        
    except Exception as e:
        print(f"Error updating password for user {username}: {e}")
        if 'conn' in locals():
            conn.rollback()
            conn.close()
        return False

def main():
    """Main function to update user passwords"""
    print("User Password Update Tool")
    print("-------------------------")
    
    # Get username and password
    username = input("Enter username to update: ").strip()
    password = getpass("Enter new password: ").strip()
    confirm = getpass("Confirm new password: ").strip()
    
    if password != confirm:
        print("Error: Passwords do not match.")
        return
    
    # Update the password
    if update_user_password(username, password):
        print("\nPassword has been updated successfully!")
    else:
        print("\nFailed to update password.")

if __name__ == "__main__":
    main()
