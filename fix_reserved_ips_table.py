#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fix Reserved IPs Table Structure
"""

import sqlite3
import logging

def fix_reserved_ips_table():
    """Fix the reserved_ips table structure"""
    try:
        print("🔧 Fixing reserved_ips table structure...")
        
        conn = sqlite3.connect('db/encrypted_data_center.db')
        cursor = conn.cursor()
        
        # Drop existing table if it exists
        cursor.execute("DROP TABLE IF EXISTS reserved_ips")
        
        # Create new table with proper structure
        cursor.execute("""
            CREATE TABLE reserved_ips (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ip_address TEXT NOT NULL,
                hq_number TEXT NOT NULL,
                scope_number TEXT NOT NULL,
                department_name TEXT,
                username TEXT,
                department TEXT,
                national_code TEXT,
                description TEXT,
                reserved_by TEXT,
                reserved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'reserved',
                UNIQUE(ip_address, hq_number, scope_number)
            )
        """)
        
        # Create indexes for better performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_reserved_ips_hq_scope ON reserved_ips(hq_number, scope_number)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_reserved_ips_ip ON reserved_ips(ip_address)")
        
        conn.commit()
        print("✅ reserved_ips table structure fixed")
        
        # Test the table
        cursor.execute("PRAGMA table_info(reserved_ips)")
        columns = cursor.fetchall()
        print("Columns in reserved_ips table:")
        for col in columns:
            print(f"  {col[1]} ({col[2]})")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Error fixing reserved_ips table: {e}")
        return False

if __name__ == "__main__":
    fix_reserved_ips_table() 