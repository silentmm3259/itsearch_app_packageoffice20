#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fix All Remaining Issues
"""

import sqlite3
import logging
import os

def fix_all_remaining_issues():
    """Fix all remaining issues in the database"""
    try:
        print("🔧 Fixing all remaining issues...")
        
        conn = sqlite3.connect('db/encrypted_data_center.db')
        cursor = conn.cursor()
        
        # Fix 1: Create missing tables for enhanced user management
        print("\n=== Fixing Enhanced User Management Tables ===")
        
        # Create users table if not exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'GUEST',
                status TEXT NOT NULL DEFAULT 'active',
                password_changed BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create user_sessions table if not exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                session_token TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        
        # Create security_logs table if not exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS security_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action TEXT NOT NULL,
                details TEXT,
                ip_address TEXT,
                user_agent TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        """)
        
        # Create reserved_ips table if not exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS reserved_ips (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ip_address TEXT NOT NULL,
                hq_number TEXT NOT NULL,
                scope_number TEXT NOT NULL,
                department_name TEXT,
                description TEXT,
                reserved_by TEXT,
                reserved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'reserved'
            )
        """)
        
        print("✅ Enhanced user management tables created")
        
        # Fix 2: Insert default ROOT user if not exists
        print("\n=== Fixing Default ROOT User ===")
        
        # Check if ROOT user exists in users table
        cursor.execute("SELECT id FROM users WHERE username = 'ROOT'")
        root_user = cursor.fetchone()
        
        if not root_user:
            # Create default ROOT user
            import hashlib
            import secrets
            
            salt = secrets.token_hex(16)
            password = "ROOT"  # Default password
            password_hash = hashlib.sha256((password + salt).encode()).hexdigest()
            
            cursor.execute("""
                INSERT INTO users (username, password_hash, salt, role, status, password_changed)
                VALUES (?, ?, ?, ?, ?, ?)
            """, ('ROOT', password_hash, salt, 'ROOT', 'active', 0))
            
            print("✅ Default ROOT user created")
        else:
            print("✅ ROOT user already exists")
        
        # Fix 3: Ensure all required columns exist in ip_ranges
        print("\n=== Fixing IP Ranges Table ===")
        
        cursor.execute("PRAGMA table_info(ip_ranges)")
        columns = [row[1] for row in cursor.fetchall()]
        
        # Add any missing columns
        missing_columns = []
        if 'range_name' not in columns:
            missing_columns.append('range_name')
        if 'department_name' not in columns:
            missing_columns.append('department_name')
        if 'number_of_ips' not in columns:
            missing_columns.append('number_of_ips')
        if 'broadcast' not in columns:
            missing_columns.append('broadcast')
        if 'gateway' not in columns:
            missing_columns.append('gateway')
        
        for column in missing_columns:
            if column == 'range_name':
                cursor.execute("ALTER TABLE ip_ranges ADD COLUMN range_name TEXT")
            elif column == 'department_name':
                cursor.execute("ALTER TABLE ip_ranges ADD COLUMN department_name TEXT DEFAULT ''")
            elif column == 'number_of_ips':
                cursor.execute("ALTER TABLE ip_ranges ADD COLUMN number_of_ips INTEGER DEFAULT 0")
            elif column == 'broadcast':
                cursor.execute("ALTER TABLE ip_ranges ADD COLUMN broadcast TEXT")
            elif column == 'gateway':
                cursor.execute("ALTER TABLE ip_ranges ADD COLUMN gateway TEXT")
        
        if missing_columns:
            print(f"✅ Added missing columns: {missing_columns}")
        else:
            print("✅ All required columns exist")
        
        # Fix 4: Update existing records with default values
        print("\n=== Updating Existing Records ===")
        
        # Update existing ip_ranges records with default values
        cursor.execute("""
            UPDATE ip_ranges 
            SET range_name = COALESCE(range_name, 'Default_Range'),
                department_name = COALESCE(department_name, 'IT'),
                number_of_ips = COALESCE(number_of_ips, 0),
                broadcast = COALESCE(broadcast, ''),
                gateway = COALESCE(gateway, '')
            WHERE range_name IS NULL 
               OR department_name IS NULL 
               OR number_of_ips IS NULL 
               OR broadcast IS NULL 
               OR gateway IS NULL
        """)
        
        updated_count = cursor.rowcount
        if updated_count > 0:
            print(f"✅ Updated {updated_count} existing records")
        else:
            print("✅ No records needed updating")
        
        conn.commit()
        conn.close()
        
        print("\n🎉 All remaining issues fixed successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error fixing remaining issues: {e}")
        return False

if __name__ == "__main__":
    fix_all_remaining_issues() 