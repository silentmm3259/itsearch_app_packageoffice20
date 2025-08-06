#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test IP Management Display Functionality
"""

import sqlite3
import tkinter as tk
from tkinter import ttk
import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_ip_display():
    """Test IP Management display functionality"""
    try:
        print("🔧 Testing IP Management Display...")
        
        # Connect to database
        conn = sqlite3.connect('db/encrypted_data_center.db')
        cursor = conn.cursor()
        
        # Check current data
        print("\n=== Current Database State ===")
        cursor.execute("SELECT COUNT(*) FROM ip_ranges")
        count = cursor.fetchone()[0]
        print(f"Records in ip_ranges: {count}")
        
        if count > 0:
            cursor.execute("SELECT * FROM ip_ranges")
            records = cursor.fetchall()
            print("Sample records:")
            for i, record in enumerate(records[:3]):  # Show first 3 records
                print(f"  Record {i+1}: {record}")
        
        # Test the load_ranges function logic
        print("\n=== Testing Load Ranges Logic ===")
        
        cursor.execute(
            "SELECT id, range_name, hq_number, scope_number, department_name, range_prefix, cidr, number_of_ips, start_ip, end_ip, gateway, broadcast, subnet_mask, description FROM ip_ranges ORDER BY hq_number, scope_number"
        )
        
        rows = cursor.fetchall()
        print(f"Found {len(rows)} records to display")
        
        for i, row in enumerate(rows):
            record_id = row[0]
            range_name = row[1]
            hq_number = row[2]
            scope_number = row[3]
            department_name = row[4]
            prefix = row[5]
            cidr = row[6]
            number_of_ips = row[7] if row[7] else 0
            start_ip = row[8]
            end_ip = row[9]
            gateway = row[10]
            broadcast = row[11]
            
            print(f"  Record {i+1}: HQ{hq_number} Scope{scope_number} {department_name} - {prefix}/{cidr} ({number_of_ips} IPs)")
            print(f"    Range: {start_ip} - {end_ip}")
            print(f"    Gateway: {gateway}, Broadcast: {broadcast}")
        
        conn.close()
        
        print("\n✅ IP Management display test completed!")
        return True
        
    except Exception as e:
        print(f"❌ IP Management display test failed: {e}")
        return False

if __name__ == "__main__":
    test_ip_display() 