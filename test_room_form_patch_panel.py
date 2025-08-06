#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for Enhanced Room Entry Form with Patch Panel
Tests the new features: patch panel field, improved UI, and bottom image preview
"""

import sqlite3
import tkinter as tk
from tkinter import ttk
import sys
import os
from PIL import Image, ImageDraw

# Add the current directory to the path so we can import our modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from room_entry import RoomEntryForm
from utils import get_logger

def create_test_images():
    """Create test images for testing"""
    photo_dir = "photos"
    os.makedirs(photo_dir, exist_ok=True)
    
    # Create a simple test image
    img = Image.new('RGB', (300, 200), color='lightblue')
    draw = ImageDraw.Draw(img)
    draw.text((150, 100), "Test Room Image", fill='black')
    
    test_image_path = os.path.join(photo_dir, "test_room.jpg")
    img.save(test_image_path)
    
    return test_image_path

def create_test_database():
    """Create a test database with sample data and images"""
    conn = sqlite3.connect(':memory:')
    cursor = conn.cursor()
    
    # Create the rooms table with patch_panel column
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
            patch_panel TEXT,
            UNIQUE(room_number),
            UNIQUE(switch_number, port_number)
        )
    ''')
    
    # Create the datacenters table (for switch number dropdown and rack names)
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
    
    # Insert test data center information with rack names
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
    
    # Create test image
    test_image_path = create_test_images()
    
    # Insert test room data with patch panel values
    test_room_data = [
        ('111', '10', 1, '1', 1, 1, test_image_path, '1A-01-15'),
        ('112', '11', 2, '1', 1, 1, test_image_path, '1A-02-20'),
        ('121', '110', 1, '1', 2, 1, test_image_path, '1B-03-10'),
        ('122', '111', 2, '1', 2, 1, '', '1B-04-25'),
    ]
    
    for data in test_room_data:
        cursor.execute('''
            INSERT INTO rooms (room_number, switch_number, port_number, data_center_number, corridor, floor, photo_path, patch_panel)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', data)
    
    conn.commit()
    return conn

def test_enhanced_room_form():
    """Test the enhanced room entry form with patch panel"""
    print("Testing Enhanced Room Entry Form with Patch Panel...")
    
    # Create test database
    conn = create_test_database()
    
    # Create root window
    root = tk.Tk()
    root.title("Enhanced Room Form with Patch Panel Test")
    root.geometry("1800x1000")
    
    # Create form
    form = RoomEntryForm(
        parent=root,
        db_name=":memory:",
        custom_font=("Vazir", 10),
        title_font=("Vazir", 12, "bold"),
        language="en",
        conn=conn
    )
    
    print("✓ Enhanced form with patch panel created successfully")
    print("✓ Test data and images loaded")
    
    # Test the new features
    print("\n--- Enhanced Features Test ---")
    
    # Test 1: Room Number Structure
    print("\nTest 1: Room Number Structure")
    print("   - Floor and Corridor dropdowns should update room prefix")
    print("   - Only third digit should be editable")
    print("   - Prefix should be displayed in blue, read-only")
    
    # Test 2: Patch Panel Field
    print("\nTest 2: Patch Panel Field")
    print("   - DC Number + Rack Name (auto-filled, read-only)")
    print("   - First dropdown: 01-10")
    print("   - Second dropdown: 01-30")
    print("   - Format: DC+Rack-XX-XX (e.g., 3A-01-21)")
    
    # Test 3: Image Preview (Bottom)
    print("\nTest 3: Image Preview (Bottom)")
    print("   - Image preview moved to bottom of page")
    print("   - Horizontal layout with image and edit button")
    print("   - Select any row in the table to see preview")
    
    # Test 4: Improved UI
    print("\nTest 4: Improved UI")
    print("   - Softer fonts and buttons")
    print("   - Better spacing and layout")
    print("   - Modern styling")
    
    # Test 5: Patch Panel Logic
    print("\nTest 5: Patch Panel Logic")
    print("   - Select Data Center Number: 3")
    print("   - Select Switch Number: 30")
    print("   - Notice Rack Name becomes 'A'")
    print("   - Select first number: 01")
    print("   - Select second number: 21")
    print("   - Result should be: 3A-01-21")
    
    print("\n--- Test Instructions ---")
    print("1. Select Floor: 2, Corridor: 3")
    print("2. Notice room prefix becomes '23' (blue, read-only)")
    print("3. Enter third digit: 5 (room becomes '235')")
    print("4. Select Data Center Number: 3")
    print("5. Select Switch Number: 30 (rack becomes 'A')")
    print("6. Select Patch Panel first number: 01")
    print("7. Select Patch Panel second number: 21")
    print("8. Notice patch panel shows: 3A-01-21")
    print("9. Enter Port Number: 10")
    print("10. Click Submit to test validation")
    print("11. Click on table rows to see bottom image preview")
    print("12. Click 'Edit' button to test edit functionality")
    
    print("\n--- Expected Behavior ---")
    print("✓ Room number prefix is read-only and blue")
    print("✓ Only third digit is editable")
    print("✓ Patch panel auto-fills DC and Rack")
    print("✓ Patch panel dropdowns work correctly")
    print("✓ Image preview shows at bottom")
    print("✓ UI is softer and more modern")
    print("✓ Edit button opens new window")
    print("✓ Validation prevents invalid submissions")
    print("✓ Form clears properly after submission")
    
    # Keep the window open for manual testing
    print("\nWindow will remain open for manual testing...")
    print("Close the window when done testing.")
    
    root.mainloop()

if __name__ == "__main__":
    test_enhanced_room_form() 