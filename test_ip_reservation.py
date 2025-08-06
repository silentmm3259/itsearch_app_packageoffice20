#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test IP Reservation Functionality
"""

import sqlite3
import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_ip_reservation():
    """Test IP Reservation functionality"""
    try:
        print("🔧 Testing IP Reservation...")
        
        # Connect to database
        conn = sqlite3.connect('db/encrypted_data_center.db')
        cursor = conn.cursor()
        
        # Check current data
        print("\n=== Current Database State ===")
        cursor.execute("SELECT COUNT(*) FROM ip_ranges")
        ip_ranges_count = cursor.fetchone()[0]
        print(f"Records in ip_ranges: {ip_ranges_count}")
        
        cursor.execute("SELECT COUNT(*) FROM reserved_ips")
        reserved_count = cursor.fetchone()[0]
        print(f"Records in reserved_ips: {reserved_count}")
        
        if ip_ranges_count > 0:
            # Get sample IP range
            cursor.execute("SELECT hq_number, scope_number, department_name, range_prefix, cidr, start_ip, end_ip, gateway FROM ip_ranges LIMIT 1")
            range_data = cursor.fetchone()
            
            if range_data:
                hq, scope, dept, prefix, cidr, start_ip, end_ip, gateway = range_data
                print(f"\nSample IP Range:")
                print(f"  HQ: {hq}, Scope: {scope}")
                print(f"  Department: {dept}")
                print(f"  Range: {prefix}/{cidr}")
                print(f"  Start IP: {start_ip}")
                print(f"  End IP: {end_ip}")
                print(f"  Gateway: {gateway}")
                
                # Test IP calculation logic
                print(f"\n=== Testing IP Calculation ===")
                
                def ip_to_int(ip):
                    parts = ip.split('.')
                    return (int(parts[0]) << 24) + (int(parts[1]) << 16) + (int(parts[2]) << 8) + int(parts[3])
                
                def int_to_ip(ip_int):
                    return f"{(ip_int >> 24) & 255}.{(ip_int >> 16) & 255}.{(ip_int >> 8) & 255}.{ip_int & 255}"
                
                start_ip_int = ip_to_int(start_ip)
                end_ip_int = ip_to_int(end_ip)
                
                # Generate all IPs in range
                all_ips = []
                for ip_int in range(start_ip_int, end_ip_int + 1):
                    all_ips.append(int_to_ip(ip_int))
                
                # Get reserved IPs
                cursor.execute("SELECT ip_address FROM reserved_ips WHERE hq_number=? AND scope_number=?", (hq, scope))
                reserved_ips = set(r[0] for r in cursor.fetchall())
                
                # Filter available IPs (exclude NET ID, BROADCAST ID, GATEWAY)
                network_id = start_ip  # First IP in range
                broadcast_id = end_ip   # Last IP in range
                gateway_ip = gateway    # Gateway IP
                
                # IPs that cannot be reserved
                non_reservable_ips = {network_id, broadcast_id, gateway_ip}
                
                # Filter available IPs
                available_ips = []
                for ip in all_ips:
                    if (ip not in reserved_ips and 
                        ip not in non_reservable_ips):
                        available_ips.append(ip)
                
                # Sort available IPs
                available_ips.sort(key=lambda x: ip_to_int(x))
                
                print(f"Total IPs in range: {len(all_ips)}")
                print(f"Network ID: {network_id}")
                print(f"Gateway: {gateway_ip}")
                print(f"Broadcast: {broadcast_id}")
                print(f"Reserved IPs: {len(reserved_ips)}")
                print(f"Available IPs: {len(available_ips)}")
                
                if available_ips:
                    print(f"First 5 available IPs: {available_ips[:5]}")
                    print(f"Last 5 available IPs: {available_ips[-5:]}")
                else:
                    print("No available IPs for reservation")
        
        conn.close()
        
        print("\n✅ IP Reservation test completed!")
        return True
        
    except Exception as e:
        print(f"❌ IP Reservation test failed: {e}")
        return False

if __name__ == "__main__":
    test_ip_reservation() 