#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk
import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from room_entry import RoomEntryForm
import sqlite3
import logging

def test_drag_drop_capability():
    """Test that drag and drop capability is only active for ROOT users and affects all users"""
    
    # Create root window
    root = tk.Tk()
    root.title("Test Drag & Drop Capability")
    root.geometry("1400x900")
    
    # Create database connection
    conn = sqlite3.connect("db/encrypted_data_center.db")
    
    # Test 1: Non-ROOT user (should not have drag capability, but should see saved positions)
    print("=== Test 1: Non-ROOT User ===")
    
    # Create a mock app with non-ROOT user
    class MockApp:
        def __init__(self):
            self.current_user = "USER"
    
    mock_app = MockApp()
    
    # Create room entry form with non-ROOT user
    room_form = RoomEntryForm(
        root, 
        "db/encrypted_data_center.db",
        ("Segoe UI", 9),
        ("Segoe UI", 12, "bold"),
        "fa",
        conn,
        mock_app
    )
    
    print("✓ Room form created with non-ROOT user")
    print("✓ Drag capability should be disabled")
    print("✓ Should see any positions saved by ROOT user")
    
    # Test 2: ROOT user (should have drag capability and can save positions)
    print("\n=== Test 2: ROOT User ===")
    
    # Create a mock app with ROOT user
    class MockRootApp:
        def __init__(self):
            self.current_user = "ROOT"
    
    mock_root_app = MockRootApp()
    
    # Create room entry form with ROOT user
    room_form_root = RoomEntryForm(
        root, 
        "db/encrypted_data_center.db",
        ("Segoe UI", 9),
        ("Segoe UI", 12, "bold"),
        "fa",
        conn,
        mock_root_app
    )
    
    print("✓ Room form created with ROOT user")
    print("✓ Drag capability should be enabled")
    print("✓ Can move fields and labels")
    print("✓ Changes will be saved for all users")
    
    # Instructions
    instructions = tk.Label(
        root,
        text="""تست قابلیت جابجایی فیلدها و برچسب‌ها:

1. کاربر عادی: قابلیت جابجایی غیرفعال است
2. کاربر ROOT: قابلیت جابجایی فعال است
3. تغییرات ROOT برای همه کاربران ذخیره می‌شود

برای تست:
- روی فیلدها و برچسب‌ها hover کنید
- اگر tooltip نشان داد، قابلیت فعال است
- فیلدها را با موس بکشید تا جابجا شوند
- تغییرات در فایل ui_positions.json ذخیره می‌شود""",
        font=("Vazir", 12),
        justify="right",
        wraplength=500
    )
    instructions.pack(pady=20)
    
    # Status label
    status_label = tk.Label(
        root,
        text="وضعیت: آماده برای تست",
        font=("Vazir", 10),
        foreground="green"
    )
    status_label.pack(pady=10)
    
    # Close button
    close_btn = tk.Button(root, text="بستن", command=root.quit)
    close_btn.pack(pady=10)
    
    print("\n=== Test Instructions ===")
    print("1. Hover over form fields and labels")
    print("2. Check if tooltips appear for ROOT user")
    print("3. Try dragging fields and labels")
    print("4. Check ui_positions.json file for saved positions")
    print("5. Close window when done testing")
    
    root.mainloop()
    root.destroy()
    conn.close()

if __name__ == "__main__":
    test_drag_drop_capability() 