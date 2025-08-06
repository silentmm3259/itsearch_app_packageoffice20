#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fix IP Ranges Table - Add all missing columns
"""

import sqlite3
import logging

def fix_ip_ranges_complete():
    """Add all missing columns to ip_ranges table"""
    try:
        conn = sqlite3.connect('db/encrypted_data_center.db')
        cursor = conn.cursor()
        
        # Check existing columns
        cursor.execute("PRAGMA table_info(ip_ranges)")
        columns = [row[1] for row in cursor.fetchall()]
        
        missing_columns = []
        
        # Check for missing columns
        if 'end_ip' not in columns:
            missing_columns.append('end_ip')
        if 'number_of_ips' not in columns:
            missing_columns.append('number_of_ips')
        if 'broadcast' not in columns:
            missing_columns.append('broadcast')
        
        if missing_columns:
            print(f"Adding missing columns: {', '.join(missing_columns)}")
            
            # Add missing columns
            for column in missing_columns:
                if column == 'end_ip':
                    cursor.execute("ALTER TABLE ip_ranges ADD COLUMN end_ip TEXT")
                elif column == 'number_of_ips':
                    cursor.execute("ALTER TABLE ip_ranges ADD COLUMN number_of_ips INTEGER DEFAULT 0")
                elif column == 'broadcast':
                    cursor.execute("ALTER TABLE ip_ranges ADD COLUMN broadcast TEXT")
            
            conn.commit()
            print(f"✅ Added columns: {', '.join(missing_columns)}")
        else:
            print("All required columns already exist")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"Error fixing ip_ranges table: {e}")
        return False

if __name__ == "__main__":
    print("Fixing IP ranges table completely...")
    if fix_ip_ranges_complete():
        print("✅ IP ranges table fixed successfully")
    else:
        print("❌ Failed to fix IP ranges table") 