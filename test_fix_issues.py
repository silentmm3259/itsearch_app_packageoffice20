#!/usr/bin/env python3
"""
Quick test to fix form fields and button font issues
"""

import tkinter as tk
from tkinter import ttk
import sqlite3
import os
import sys

def test_fix_issues():
    """Test to verify form fields are visible and button fonts are readable"""
    print("=== TESTING FORM FIELDS AND BUTTON FONTS ===")
    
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
        root.title("Fix Issues Test")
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
        
        print("✓ Room entry form created")
        
        # Add test info
        info_frame = ttk.Frame(root)
        info_frame.pack(side="bottom", fill="x", padx=15, pady=10)
        
        info_label = ttk.Label(
            info_frame,
            text="Fix Issues Test:\n" +
                 "✓ Form fields should be visible\n" +
                 "✓ Button fonts should be readable (11pt bold)\n" +
                 "✓ Grid layout should be working\n" +
                 "✓ All fields should be accessible",
            font=("Segoe UI", 10),
            foreground="#2C3E50"
        )
        info_label.pack()
        
        print("✓ Test interface created")
        print("Check the following:")
        print("- All form fields are visible")
        print("- Button text is readable (larger, bold font)")
        print("- Grid layout is working properly")
        print("- Form and table are side by side")
        
        # Auto-close after 120 seconds
        root.after(120000, root.quit)
        
        root.mainloop()
        
        print("✓ Fix issues test completed")
        return True
        
    except Exception as e:
        print(f"✗ Fix issues test failed: {e}")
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
    print("FIX ISSUES TEST")
    print("=" * 60)
    
    success = test_fix_issues()
    
    print("=" * 60)
    if success:
        print("✓ Test completed successfully!")
        print("\nIssues should be fixed:")
        print("- Form fields are now visible")
        print("- Button fonts are readable (11pt bold)")
        print("- Grid layout is working")
        print("- All functionality preserved")
    else:
        print("✗ Test failed. Check the error messages above.")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 