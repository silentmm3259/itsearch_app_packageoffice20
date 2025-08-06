#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fix IP Ranges Table - Add missing department_name column
"""

import sqlite3
import logging

def fix_ip_ranges_department():
    """Add missing department_name column to ip_ranges table"""
    try:
        conn = sqlite3.connect('db/encrypted_data_center.db')
        cursor = conn.cursor()
        
        # Check if department_name column exists
        cursor.execute("PRAGMA table_info(ip_ranges)")
        columns = [row[1] for row in cursor.fetchall()]
        
        if 'department_name' not in columns:
            print("Adding department_name column to ip_ranges table...")
            
            # Add department_name column
            cursor.execute("ALTER TABLE ip_ranges ADD COLUMN department_name TEXT DEFAULT ''")
            
            # Update existing records with default department name
            cursor.execute("UPDATE ip_ranges SET department_name = 'IT' WHERE department_name IS NULL OR department_name = ''")
            
            conn.commit()
            print("✅ department_name column added successfully")
        else:
            print("department_name column already exists")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"Error fixing ip_ranges department: {e}")
        return False

if __name__ == "__main__":
    print("Fixing IP ranges department column...")
    if fix_ip_ranges_department():
        print("✅ IP ranges department column fixed successfully")
    else:
        print("❌ Failed to fix IP ranges department column") 