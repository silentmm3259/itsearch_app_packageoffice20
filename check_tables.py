#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Check Database Tables
"""

import sqlite3

def check_tables():
    """Check all tables in the database"""
    try:
        conn = sqlite3.connect('db/encrypted_data_center.db')
        cursor = conn.cursor()
        
        # Get all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        print("Tables in database:")
        for table in tables:
            print(f"  {table[0]}")
        
        # Check ip_ranges table
        print("\nChecking ip_ranges table:")
        cursor.execute("SELECT COUNT(*) FROM ip_ranges")
        count = cursor.fetchone()[0]
        print(f"  Records in ip_ranges: {count}")
        
        if count > 0:
            cursor.execute("SELECT * FROM ip_ranges LIMIT 1")
            record = cursor.fetchone()
            print(f"  Sample record: {record}")
        
        # Check reserved_ips table
        print("\nChecking reserved_ips table:")
        try:
            cursor.execute("SELECT COUNT(*) FROM reserved_ips")
            count = cursor.fetchone()[0]
            print(f"  Records in reserved_ips: {count}")
        except Exception as e:
            print(f"  Error accessing reserved_ips: {e}")
        
        conn.close()
        
    except Exception as e:
        print(f"Error checking tables: {e}")

if __name__ == "__main__":
    check_tables() 