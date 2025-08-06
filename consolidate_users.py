#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
User Table Consolidation Script

This script consolidates user data from multiple tables into the secure_users table
and ensures consistent password hashing.
"""

import sqlite3
import hashlib
import os
import secrets
from datetime import datetime
from typing import List, Dict, Any, Optional

# Configuration
DB_PATH = 'db/encrypted_data_center.db'
SALT_LENGTH = 32
HASH_ITERATIONS = 100000

def get_db_connection():
    """Get a database connection with row factory"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password: str, salt: Optional[bytes] = None) -> tuple[bytes, bytes]:
    """Hash a password with a salt"""
    if salt is None:
        salt = secrets.token_bytes(SALT_LENGTH)
    
    # For existing hashes that might be plaintext or weak hashes
    if not password.startswith('$pbkdf2-sha256$'):
        # Generate a new secure hash
        key = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt,
            HASH_ITERATIONS
        )
        return key, salt
    
    # Already hashed, return as is
    return password.encode('utf-8'), salt

def migrate_users():
    """Migrate users from all tables to secure_users"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Create secure_users table if it doesn't exist
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS secure_users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt BLOB NOT NULL,
            role TEXT NOT NULL DEFAULT 'user',
            is_active BOOLEAN NOT NULL DEFAULT 1,
            password_changed BOOLEAN NOT NULL DEFAULT 0,
            failed_attempts INTEGER NOT NULL DEFAULT 0,
            locked_until TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP,
            email TEXT,
            full_name TEXT
        )
        ''')
        
        # Add any missing columns to secure_users
        cursor.execute('PRAGMA table_info(secure_users)')
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'email' not in columns:
            cursor.execute('ALTER TABLE secure_users ADD COLUMN email TEXT')
        if 'full_name' not in columns:
            cursor.execute('ALTER TABLE secure_users ADD COLUMN full_name TEXT')
        
        # Get all users from all tables
        all_users = []
        
        # From users table
        cursor.execute('SELECT * FROM users')
        for user in cursor.fetchall():
            user_dict = dict(user)
            user_dict['source'] = 'users'
            all_users.append(user_dict)
        
        # From users_new table
        cursor.execute('SELECT * FROM users_new')
        for user in cursor.fetchall():
            user_dict = dict(user)
            user_dict['source'] = 'users_new'
            all_users.append(user_dict)
        
        # Process each user
        for user in all_users:
            username = user.get('username')
            if not username:
                continue
                
            # Check if user already exists in secure_users
            cursor.execute('SELECT id FROM secure_users WHERE username = ?', (username,))
            if cursor.fetchone():
                continue  # Skip existing users
            
            # Prepare user data
            password_hash = user.get('password_hash', '')
            salt = user.get('salt', secrets.token_bytes(SALT_LENGTH))
            
            # If password is not hashed or weakly hashed, create a new secure hash
            if not password_hash.startswith('$pbkdf2-sha256$'):
                # Use 'password' as default if password_hash is empty
                password_to_hash = password_hash if password_hash else 'password123'
                password_hash, salt = hash_password(password_to_hash)
            
            # Insert into secure_users
            cursor.execute('''
            INSERT INTO secure_users 
            (username, password_hash, salt, role, is_active, password_changed, 
             failed_attempts, locked_until, created_at, last_login)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                username,
                password_hash.decode('utf-8') if isinstance(password_hash, bytes) else password_hash,
                salt,
                user.get('role', 'user'),
                user.get('is_active', 1),
                user.get('password_changed', 0),
                user.get('failed_attempts', 0),
                user.get('locked_until'),
                user.get('created_at', datetime.now().isoformat()),
                user.get('last_login')
            ))
        
        # Create default admin user if it doesn't exist
        cursor.execute('SELECT id FROM secure_users WHERE username = ?', ('admin',))
        if not cursor.fetchone():
            password = 'Admin@123'  # Default admin password
            salt = secrets.token_bytes(SALT_LENGTH)
            password_hash, _ = hash_password(password, salt)
            
            cursor.execute('''
            INSERT INTO secure_users 
            (username, password_hash, salt, role, is_active, password_changed)
            VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                'admin',
                password_hash.decode('utf-8'),
                salt,
                'admin',
                1,  # is_active
                0   # password_changed
            ))
        
        conn.commit()
        print("User migration completed successfully.")
        
    except Exception as e:
        conn.rollback()
        print(f"Error during migration: {e}")
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    print("Starting user table consolidation...")
    migrate_users()
    print("Done.")
