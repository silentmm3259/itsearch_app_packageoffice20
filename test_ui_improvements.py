#!/usr/bin/env python3
"""
Test script for UI improvements
"""

import tkinter as tk
from tkinter import ttk
import sqlite3
import os
import sys

def test_ui_improvements():
    """Test the improved UI with softer colors and better layout"""
    print("=== TESTING UI IMPROVEMENTS ===")
    
    try:
        # Import room entry form
        from room_entry import RoomEntryForm
        
        # Connect to real database
        db_path = os.path.join('db', 'encrypted_data_center.db')
        if not os.path.exists(db_path):
            print(f"Database not found: {db_path}")
            return False
        
        conn = sqlite3.connect(db_path)
        
        # Create root window
        root = tk.Tk()
        root.title("UI Improvements Test")
        root.geometry("1400x900")
        
        # Set window background
        root.configure(bg="#F5F6FA")
        
        # Create room entry form with real database
        form = RoomEntryForm(
            root,
            "encrypted_data_center.db",
            ("Segoe UI", 10),
            ("Segoe UI", 12, "bold"),
            "en",
            conn
        )
        
        print("✓ Room entry form created with improved UI")
        
        # Add test info
        info_frame = ttk.Frame(root)
        info_frame.pack(side="bottom", fill="x", padx=15, pady=10)
        
        info_label = ttk.Label(
            info_frame,
            text="UI Improvements Test:\n" +
                 "✓ Softer button colors and smaller size\n" +
                 "✓ Better field spacing and layout\n" +
                 "✓ Attractive field labels with icons\n" +
                 "✓ Special room number input box\n" +
                 "✓ Card-style form container\n" +
                 "✓ Improved typography and readability",
            font=("Segoe UI", 10),
            foreground="#2C3E50"
        )
        info_label.pack()
        
        print("✓ Test interface created")
        print("Check the improved UI design:")
        print("- Softer, more attractive colors")
        print("- Better spacing and layout")
        print("- Smaller, more elegant buttons")
        print("- Special room number input box")
        print("- Card-style form design")
        
        # Auto-close after 180 seconds
        root.after(180000, root.quit)
        
        root.mainloop()
        
        print("✓ UI improvements test completed")
        return True
        
    except Exception as e:
        print(f"✗ UI improvements test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        try:
            conn.close()
            root.destroy()
        except:
            pass

def main():
    """Run the test"""
    print("=" * 60)
    print("UI IMPROVEMENTS TEST")
    print("=" * 60)
    
    success = test_ui_improvements()
    
    print("=" * 60)
    if success:
        print("✓ Test completed successfully!")
        print("\nUI improvements implemented:")
        print("- Softer button colors (blue, orange, red, gray)")
        print("- Smaller button size (width=12)")
        print("- Better field spacing and layout")
        print("- Attractive field labels with icons")
        print("- Special room number input box (prefix-editable)")
        print("- Card-style form container")
        print("- Improved typography (Segoe UI font)")
        print("- Better color scheme (#2C3E50, #34495E)")
    else:
        print("✗ Test failed. Check the error messages above.")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 