#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fix IP Ranges Table - Add missing cidr column
"""

import sqlite3
import logging

def fix_ip_ranges_table():
    """Add missing cidr column to ip_ranges table"""
    try:
        conn = sqlite3.connect('db/encrypted_data_center.db')
        cursor = conn.cursor()
        
        # Check if cidr column exists
        cursor.execute("PRAGMA table_info(ip_ranges)")
        columns = [row[1] for row in cursor.fetchall()]
        
        if 'cidr' not in columns:
            print("Adding cidr column to ip_ranges table...")
            
            # Add cidr column
            cursor.execute("ALTER TABLE ip_ranges ADD COLUMN cidr INTEGER DEFAULT 24")
            
            # Update existing records with calculated CIDR values
            cursor.execute("SELECT id, start_ip, end_ip FROM ip_ranges")
            records = cursor.fetchall()
            
            for record_id, start_ip, end_ip in records:
                if start_ip and end_ip:
                    # Calculate CIDR based on IP range
                    cidr = calculate_cidr_from_range(start_ip, end_ip)
                    cursor.execute("UPDATE ip_ranges SET cidr = ? WHERE id = ?", (cidr, record_id))
            
            conn.commit()
            print(f"Updated {len(records)} records with CIDR values")
        else:
            print("CIDR column already exists")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"Error fixing ip_ranges table: {e}")
        return False

def calculate_cidr_from_range(start_ip, end_ip):
    """Calculate CIDR from IP range"""
    try:
        # Convert IPs to integers
        start_int = ip_to_int(start_ip)
        end_int = ip_to_int(end_ip)
        
        # Calculate network size
        network_size = end_int - start_int + 1
        
        # Find CIDR
        for cidr in range(32, -1, -1):
            if 2 ** (32 - cidr) >= network_size:
                return cidr
        
        return 24  # Default fallback
    except:
        return 24  # Default fallback

def ip_to_int(ip):
    """Convert IP address to integer"""
    try:
        parts = ip.split('.')
        return int(parts[0]) * 16777216 + int(parts[1]) * 65536 + int(parts[2]) * 256 + int(parts[3])
    except:
        return 0

if __name__ == "__main__":
    print("Fixing IP ranges table...")
    if fix_ip_ranges_table():
        print("✅ IP ranges table fixed successfully")
    else:
        print("❌ Failed to fix IP ranges table") 