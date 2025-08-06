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

def test_root_resize_capability():
    """Test that resize capability is only active for ROOT users"""
    
    # Create root window
    root = tk.Tk()
    root.title("Test ROOT Resize Capability")
    root.geometry("1200x800")
    
    # Create database connection
    conn = sqlite3.connect("db/encrypted_data_center.db")
    
    # Test 1: Non-ROOT user (should not have resize capability)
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
    print("✓ Resize capability should be disabled")
    
    # Test 2: ROOT user (should have resize capability)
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
    print("✓ Resize capability should be enabled")
    
    # Instructions
    instructions = tk.Label(
        root,
        text="""تست قابلیت تغییر اندازه فقط برای کاربر ROOT:

1. کاربر عادی: قابلیت تغییر اندازه غیرفعال است
2. کاربر ROOT: قابلیت تغییر اندازه فعال است

برای تست:
- روی فیلدها hover کنید
- اگر tooltip نشان داد، قابلیت فعال است
- اگر tooltip نشان نداد، قابلیت غیرفعال است""",
        font=("Vazir", 12),
        justify="right",
        wraplength=400
    )
    instructions.pack(pady=20)
    
    # Close button
    close_btn = tk.Button(root, text="بستن", command=root.quit)
    close_btn.pack(pady=10)
    
    print("\n=== Test Instructions ===")
    print("1. Hover over form fields")
    print("2. Check if tooltips appear")
    print("3. Tooltips should only appear for ROOT user")
    print("4. Close window when done testing")
    
    root.mainloop()
    root.destroy()
    conn.close()

if __name__ == "__main__":
    test_root_resize_capability() 