#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reset Admin Lockout

This script resets the admin account's lockout status.
"""

import sqlite3

def reset_admin_lockout():
    """Reset the admin account's lockout status"""
    db_path = 'db/encrypted_data_center.db'
    
    try:
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            
            # Reset failed attempts and clear lockout
            cursor.execute("""
                UPDATE secure_users 
                SET failed_attempts = 0,
                    locked_until = NULL
                WHERE username = 'admin'
            """)
            
            # Verify the update
            cursor.execute("""
                SELECT username, failed_attempts, locked_until 
                FROM secure_users 
                WHERE username = 'admin'
            """)
            
            result = cursor.fetchone()
            if result:
                print(f"✅ Admin account lockout reset successful")
                print(f"   Username: {result[0]}")
                print(f"   Failed attempts: {result[1]}")
                print(f"   Locked until: {result[2]}")
            else:
                print("❌ Admin account not found")
                
            conn.commit()
            
    except sqlite3.Error as e:
        print(f"❌ Database error: {e}")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    print("Resetting admin account lockout status...")
    reset_admin_lockout()
