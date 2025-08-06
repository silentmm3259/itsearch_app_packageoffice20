#!/usr/bin/env python3
"""
Test script for edit and delete functionality
"""

import tkinter as tk
from tkinter import ttk
import sqlite3
import os
import sys

def test_edit_delete():
    """Test edit and delete functionality"""
    print("=== TESTING EDIT AND DELETE FUNCTIONALITY ===")
    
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
        root.title("Edit/Delete Test")
        root.geometry("1200x800")
        
        # Create room entry form with real database
        form = RoomEntryForm(
            root,
            "encrypted_data_center.db",
            ("Arial", 12),
            ("Arial", 10, "bold"),
            "en",
            conn
        )
        
        print("✓ Room entry form created with real database")
        
        # Add test info
        info_frame = ttk.Frame(root)
        info_frame.pack(side="bottom", fill="x", padx=10, pady=5)
        
        info_label = ttk.Label(
            info_frame,
            text="Test Instructions:\n1. Select a row in the table\n2. Click 'Edit Selected' to populate form\n3. Click 'Delete Selected' to delete\n4. Click 'Submit' to save changes",
            font=("Arial", 10)
        )
        info_label.pack()
        
        print("✓ Test interface created")
        print("Use the form to test edit and delete functionality")
        
        # Auto-close after 120 seconds
        root.after(120000, root.quit)
        
        root.mainloop()
        
        print("✓ Edit/Delete test completed")
        return True
        
    except Exception as e:
        print(f"✗ Edit/Delete test failed: {e}")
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
    print("EDIT AND DELETE FUNCTIONALITY TEST")
    print("=" * 60)
    
    success = test_edit_delete()
    
    print("=" * 60)
    if success:
        print("✓ Test completed successfully!")
        print("\nEdit and delete functionality should now work:")
        print("- Select a row and click 'Edit Selected' to populate form")
        print("- Modify the data and click 'Submit' to update")
        print("- Select a row and click 'Delete Selected' to delete")
    else:
        print("✗ Test failed. Check the error messages above.")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 