#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for Enhanced Room Entry Form
Tests the new features: restricted room number editing, image preview, and edit functionality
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
    
    # Create test image
    test_image_path = create_test_images()
    
    # Insert test room data with images
    test_room_data = [
        ('111', '10', 1, '1', 1, 1, test_image_path),
        ('112', '11', 2, '1', 1, 1, test_image_path),
        ('121', '110', 1, '1', 2, 1, test_image_path),
        ('122', '111', 2, '1', 2, 1, ''),
    ]
    
    for data in test_room_data:
        cursor.execute('''
            INSERT INTO rooms (room_number, switch_number, port_number, data_center_number, corridor, floor, photo_path)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', data)
    
    conn.commit()
    return conn

def test_enhanced_room_form():
    """Test the enhanced room entry form"""
    print("Testing Enhanced Room Entry Form...")
    
    # Create test database
    conn = create_test_database()
    
    # Create root window
    root = tk.Tk()
    root.title("Enhanced Room Form Test")
    root.geometry("1600x900")
    
    # Create form
    form = RoomEntryForm(
        parent=root,
        db_name=":memory:",
        custom_font=("Vazir", 10),
        title_font=("Vazir", 12, "bold"),
        language="en",
        conn=conn
    )
    
    print("✓ Enhanced form created successfully")
    print("✓ Test data and images loaded")
    
    # Test the new features
    print("\n--- Enhanced Features Test ---")
    
    # Test 1: Room Number Structure
    print("\nTest 1: Room Number Structure")
    print("   - Floor and Corridor dropdowns should update room prefix")
    print("   - Only third digit should be editable")
    print("   - Prefix should be displayed in blue, read-only")
    
    # Test 2: Image Preview
    print("\nTest 2: Image Preview")
    print("   - Select any row in the table")
    print("   - Image preview should appear on the right")
    print("   - Images should be resized to fit preview area")
    print("   - 'No image available' for rooms without photos")
    
    # Test 3: Edit Functionality
    print("\nTest 3: Edit Functionality")
    print("   - Select a row in the table")
    print("   - Click 'Edit' button in image preview area")
    print("   - New edit window should open")
    print("   - Original window should remain open")
    
    # Test 4: Validation
    print("\nTest 4: Validation")
    print("   - Try entering invalid room numbers")
    print("   - Try submitting without required fields")
    print("   - Check duplicate prevention")
    
    print("\n--- Test Instructions ---")
    print("1. Select Floor: 2, Corridor: 3")
    print("2. Notice room prefix becomes '23' (blue, read-only)")
    print("3. Enter third digit: 5 (room becomes '235')")
    print("4. Select Data Center Number: 1")
    print("5. Select Switch Number from dropdown")
    print("6. Enter Port Number: 10")
    print("7. Click Submit to test validation")
    print("8. Click on table rows to see image preview")
    print("9. Click 'Edit' button to test edit functionality")
    
    print("\n--- Expected Behavior ---")
    print("✓ Room number prefix is read-only and blue")
    print("✓ Only third digit is editable")
    print("✓ Image preview shows when selecting table rows")
    print("✓ Edit button opens new window")
    print("✓ Validation prevents invalid submissions")
    print("✓ Form clears properly after submission")
    
    # Keep the window open for manual testing
    print("\nWindow will remain open for manual testing...")
    print("Close the window when done testing.")
    
    root.mainloop()

if __name__ == "__main__":
    test_enhanced_room_form() 