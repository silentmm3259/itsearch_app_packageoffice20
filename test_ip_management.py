#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test IP Management Functionality
"""

import sqlite3
import logging

def test_ip_management():
    """Test IP Management functionality"""
    try:
        print("🔧 Testing IP Management...")
        
        # Connect to database
        conn = sqlite3.connect('db/encrypted_data_center.db')
        cursor = conn.cursor()
        
        # Test 1: Check table structure
        print("\n=== Testing Table Structure ===")
        cursor.execute("PRAGMA table_info(ip_ranges)")
        columns = cursor.fetchall()
        print(f"✅ Found {len(columns)} columns in ip_ranges table")
        
        required_columns = ['id', 'range_name', 'hq_number', 'scope_number', 'department_name', 
                          'range_prefix', 'cidr', 'number_of_ips', 'start_ip', 'end_ip', 
                          'gateway', 'broadcast', 'subnet_mask', 'description']
        
        missing_columns = []
        for col in required_columns:
            if not any(row[1] == col for row in columns):
                missing_columns.append(col)
        
        if missing_columns:
            print(f"❌ Missing columns: {missing_columns}")
        else:
            print("✅ All required columns exist")
        
        # Test 2: Test INSERT operation
        print("\n=== Testing INSERT Operation ===")
        test_data = {
            'range_name': 'HQ1_Scope1_IT',
            'hq_number': '1',
            'scope_number': '1',
            'department_name': 'IT',
            'range_prefix': '192.168.1.0',
            'cidr': 24,
            'number_of_ips': 256,
            'start_ip': '192.168.1.0',
            'end_ip': '192.168.1.255',
            'gateway': '192.168.1.1',
            'broadcast': '192.168.1.255',
            'subnet_mask': '/24',
            'description': 'HQ1 Scope1 IT'
        }
        
        try:
            cursor.execute("""
                INSERT INTO ip_ranges 
                (range_name, hq_number, scope_number, department_name, range_prefix, cidr, 
                 number_of_ips, start_ip, end_ip, gateway, broadcast, subnet_mask, description, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'), datetime('now'))
            """, (
                test_data['range_name'], test_data['hq_number'], test_data['scope_number'],
                test_data['department_name'], test_data['range_prefix'], test_data['cidr'],
                test_data['number_of_ips'], test_data['start_ip'], test_data['end_ip'],
                test_data['gateway'], test_data['broadcast'], test_data['subnet_mask'],
                test_data['description']
            ))
            conn.commit()
            print("✅ Test INSERT successful")
            
            # Test 3: Test SELECT operation
            print("\n=== Testing SELECT Operation ===")
            cursor.execute("SELECT * FROM ip_ranges WHERE range_name = ?", (test_data['range_name'],))
            result = cursor.fetchone()
            if result:
                print("✅ Test SELECT successful")
                print(f"   Found record: {result[1]}")  # range_name
            else:
                print("❌ Test SELECT failed")
            
            # Test 4: Clean up test data
            print("\n=== Cleaning Up Test Data ===")
            cursor.execute("DELETE FROM ip_ranges WHERE range_name = ?", (test_data['range_name'],))
            conn.commit()
            print("✅ Test data cleaned up")
            
        except Exception as e:
            print(f"❌ Test INSERT failed: {e}")
        
        conn.close()
        print("\n🎉 IP Management test completed!")
        return True
        
    except Exception as e:
        print(f"❌ IP Management test failed: {e}")
        return False

if __name__ == "__main__":
    test_ip_management() 