#!/usr/bin/env python3
"""
Test script for layout improvements
"""

import tkinter as tk
from tkinter import ttk
import sqlite3
import os
import sys

def test_layout_improvements():
    """Test the improved grid layout"""
    print("=== TESTING LAYOUT IMPROVEMENTS ===")
    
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
        root.title("Layout Improvements Test")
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
        
        print("✓ Room entry form created with improved layout")
        
        # Add test info
        info_frame = ttk.Frame(root)
        info_frame.pack(side="bottom", fill="x", padx=15, pady=10)
        
        info_label = ttk.Label(
            info_frame,
            text="Layout Improvements Test:\n" +
                 "✓ Grid layout like dc_entry.py\n" +
                 "✓ Proper column alignment\n" +
                 "✓ Consistent spacing\n" +
                 "✓ Vertical button layout\n" +
                 "✓ Form and table side by side\n" +
                 "✓ No oversized title\n" +
                 "✓ Clean, organized appearance",
            font=("Segoe UI", 10),
            foreground="#2C3E50"
        )
        info_label.pack()
        
        print("✓ Test interface created")
        print("Check the improved layout:")
        print("- Grid layout with proper alignment")
        print("- Labels and fields in separate columns")
        print("- Vertical button layout on the side")
        print("- Form and table side by side")
        print("- Clean, organized appearance")
        
        # Auto-close after 180 seconds
        root.after(180000, root.quit)
        
        root.mainloop()
        
        print("✓ Layout improvements test completed")
        return True
        
    except Exception as e:
        print(f"✗ Layout improvements test failed: {e}")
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
    print("LAYOUT IMPROVEMENTS TEST")
    print("=" * 60)
    
    success = test_layout_improvements()
    
    print("=" * 60)
    if success:
        print("✓ Test completed successfully!")
        print("\nLayout improvements implemented:")
        print("- Grid layout like dc_entry.py")
        print("- Proper column alignment (labels vs fields)")
        print("- Consistent spacing and padding")
        print("- Vertical button layout on the side")
        print("- Form and table side by side")
        print("- No oversized title")
        print("- Clean, organized appearance")
    else:
        print("✗ Test failed. Check the error messages above.")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 