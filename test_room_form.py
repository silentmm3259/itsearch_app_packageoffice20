#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for Room Entry Form with New Field Logic
Tests the updated form with new field order and validation logic
"""

import sqlite3
import tkinter as tk
from tkinter import ttk
import sys
import os

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from room_entry import RoomEntryForm
from utils import get_logger

def create_test_database():
    """Create a test database with sample data"""
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    
    # Create the rooms table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_number TEXT NOT NULL,
            switch_number TEXT NOT NULL,
            port_number INTEGER NOT NULL,
            data_center_number TEXT,
            corridor INTEGER NOT NULL,
            floor INTEGER NOT NULL,
            photo_path TEXT,
            UNIQUE(room_number),
            UNIQUE(switch_number, port_number)
        )
    ''')
    
    # Create the datacenters table (for switch number dropdown)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS datacenters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dc_number TEXT NOT NULL,
            floor INTEGER NOT NULL,
            corridor INTEGER NOT NULL,
            rack_name TEXT NOT NULL,
            switch_number TEXT NOT NULL,
            UNIQUE(floor, corridor, dc_number, rack_name, switch_number)
        )
    ''')
    
    # Insert test data center information
    test_dc_data = [
        ('1', 1, 1, 'A', '10'),
        ('1', 1, 1, 'A', '11'),
        ('1', 1, 1, 'B', '110'),
        ('1', 1, 1, 'B', '111'),
        ('2', 1, 2, 'A', '20'),
        ('2', 1, 2, 'A', '21'),
        ('2', 1, 2, 'B', '120'),
        ('2', 1, 2, 'B', '121'),
        ('3', 2, 1, 'A', '30'),
        ('3', 2, 1, 'A', '31'),
        ('3', 2, 1, 'B', '130'),
        ('3', 2, 1, 'B', '131'),
    ]
    
    for data in test_dc_data:
        cursor.execute('''
            INSERT INTO datacenters (dc_number, floor, corridor, rack_name, switch_number)
            VALUES (?, ?, ?, ?, ?)
        ''', data)
    
    # Insert test room data
    test_room_data = [
        ('111', '10', 1, '1', 1, 1, ''),
        ('112', '11', 2, '1', 1, 1, ''),
        ('121', '110', 1, '1', 2, 1, ''),
        ('122', '111', 2, '1', 2, 1, ''),
    ]
    
    for data in test_room_data:
        cursor.execute('''
            INSERT INTO rooms (room_number, switch_number, port_number, data_center_number, corridor, floor, photo_path)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', data)
    
    conn.commit()
    return conn

def test_room_form():
    """Test the room entry form with new logic"""
    print("Testing Room Entry Form with New Field Logic...")
    
    # Create test database
    conn = create_test_database()
    
    # Create root window
    root = tk.Tk()
    root.title("Room Form Test - New Logic")
    root.geometry("1400x800")
    
    # Create form
    form = RoomEntryForm(
        parent=root,
        db_name=":memory:",
        custom_font=("Vazir", 10),
        title_font=("Vazir", 12, "bold"),
        language="en",
        conn=conn
    )
    
    print("✓ Form created successfully")
    print("✓ Test data loaded into database")
    
    # Test the new field logic
    print("\n--- New Field Logic Test ---")
    
    # Test 1: Floor and Corridor selection
    print("\nTest 1: Floor and Corridor Selection")
    print("   - Floor dropdown should have values 1-6")
    print("   - Corridor dropdown should have values 1-7")
    
    # Test 2: Room number auto-fill
    print("\nTest 2: Room Number Auto-fill")
    print("   - Select Floor: 2, Corridor: 3")
    print("   - Room number should auto-fill to '23'")
    print("   - User can enter 3rd digit (e.g., '5' for room '235')")
    
    # Test 3: Data Center Number dropdown
    print("\nTest 3: Data Center Number Dropdown")
    print("   - DC Number dropdown should have values 1-9")
    
    # Test 4: Switch Number dropdown
    print("\nTest 4: Switch Number Dropdown")
    print("   - Select DC Number: 1")
    print("   - Switch Number dropdown should show: 10, 11, 110, 111")
    print("   - Select DC Number: 2")
    print("   - Switch Number dropdown should show: 20, 21, 120, 121")
    
    # Test 5: Validation
    print("\nTest 5: Validation")
    print("   - Room number must be 3 digits")
    print("   - Room number must match floor + corridor")
    print("   - Port number must be 1-48")
    print("   - No duplicate room numbers")
    print("   - No duplicate switch+port combinations")
    
    print("\n--- Test Instructions ---")
    print("1. Select Floor: 2, Corridor: 3")
    print("2. Enter room number: 235 (should auto-fill 23, you enter 5)")
    print("3. Select Data Center Number: 1")
    print("4. Select Switch Number from dropdown")
    print("5. Enter Port Number: 10")
    print("6. Click Submit to test validation")
    print("7. Try entering invalid data to test error messages")
    
    print("\n--- Expected Behavior ---")
    print("✓ Floor and Corridor are dropdowns")
    print("✓ Room number auto-fills first 2 digits")
    print("✓ DC Number is dropdown 1-9")
    print("✓ Switch Number loads from datacenters table")
    print("✓ Port Number accepts 1-48")
    print("✓ Photo Path is optional")
    print("✓ Validation prevents invalid submissions")
    
    # Keep the window open for manual testing
    print("\nWindow will remain open for manual testing...")
    print("Close the window when done testing.")
    
    root.mainloop()

if __name__ == "__main__":
    test_room_form() 