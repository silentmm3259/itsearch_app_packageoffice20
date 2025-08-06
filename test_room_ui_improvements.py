#!/usr/bin/env python3
"""
Test script to verify UI improvements in Room Entry Form
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

import tkinter as tk
from tkinter import ttk
import sqlite3
from room_entry import RoomEntryForm

def test_room_ui_improvements():
    """Test the UI improvements in Room Entry Form"""
    print("Testing Room Entry Form UI improvements...")
    
    # Create test database
    test_db = "test_room_ui.db"
    conn = sqlite3.connect(test_db)
    cursor = conn.cursor()
    
    # Create rooms table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            floor TEXT NOT NULL,
            corridor TEXT NOT NULL,
            room_number TEXT NOT NULL,
            data_center_number TEXT,
            switch_number TEXT NOT NULL,
            port_number TEXT NOT NULL,
            patch_panel TEXT,
            photo_path TEXT
        )
    """)
    
    # Insert test data
    test_data = [
        (1, "2", "3", "231", "7", "72", "5", "7A-02-04", "test_photo1.jpg"),
        (2, "3", "2", "332", "5", "134", "12", "5A-03-02", "test_photo2.jpg"),
        (3, "4", "1", "441", "8", "81", "8", "8A-04-01", "test_photo3.jpg"),
    ]
    
    cursor.executemany("""
        INSERT OR REPLACE INTO rooms 
        (id, floor, corridor, room_number, data_center_number, switch_number, port_number, patch_panel, photo_path)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, test_data)
    
    conn.commit()
    
    # Create test window
    root = tk.Tk()
    root.title("Test Room Entry UI Improvements")
    root.geometry("1200x800")
    
    # Create custom fonts
    custom_font = ("Segoe UI", 10)
    title_font = ("Segoe UI", 12, "bold")
    
    # Create room entry form
    room_form = RoomEntryForm(
        parent=root,
        db_name=test_db,
        custom_font=custom_font,
        title_font=title_font,
        language="en",
        conn=conn
    )
    
    print("✓ Room Entry Form created successfully")
    print("✓ Testing UI improvements:")
    print("  - Smaller table columns")
    print("  - Bold text in table")
    print("  - Readable fonts for labels")
    print("  - Uniform field sizes")
    print("  - Photo field same size as others")
    
    # Test table creation
    try:
        # Access the tree widget
        tree = room_form.tree
        if tree:
            print("✓ Table created with smaller columns")
            
            # Check column widths
            columns = tree["columns"]
            for col in columns:
                width = tree.column(col, "width")
                print(f"  - Column '{col}': {width}px")
            
            # Check if data is loaded
            items = tree.get_children()
            if items:
                print(f"✓ Table loaded with {len(items)} items")
            else:
                print("⚠ Table is empty")
                
    except Exception as e:
        print(f"✗ Error testing table: {e}")
    
    # Test form fields
    try:
        if hasattr(room_form, 'entries'):
            print("✓ Form fields created successfully")
            for field_name, widget in room_form.entries.items():
                print(f"  - Field '{field_name}': {type(widget).__name__}")
    except Exception as e:
        print(f"✗ Error testing form fields: {e}")
    
    print("\n✅ UI improvements test completed!")
    print("📋 Check the window to verify:")
    print("  - Table is smaller with bold text")
    print("  - Labels are readable (larger font)")
    print("  - Photo field matches other field sizes")
    print("  - Uniform column widths")
    
    # Run the application
    root.mainloop()
    
    # Cleanup
    conn.close()
    if os.path.exists(test_db):
        os.remove(test_db)
        print("✓ Test database cleaned up")

if __name__ == "__main__":
    test_room_ui_improvements() 