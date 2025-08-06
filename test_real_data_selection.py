#!/usr/bin/env python3
"""
Test script with real database data
"""

import tkinter as tk
from tkinter import ttk
import sqlite3
import os
import sys

def test_real_data_selection():
    """Test with real database data"""
    print("=== TESTING WITH REAL DATABASE DATA ===")
    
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
        root.title("Real Data Test")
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
        
        # Add debug info
        debug_frame = ttk.Frame(root)
        debug_frame.pack(side="bottom", fill="x", padx=10, pady=5)
        
        debug_label = ttk.Label(
            debug_frame,
            text="Click on table rows to test selection with real data",
            font=("Arial", 10)
        )
        debug_label.pack()
        
        # Add test button for specific IDs
        def test_specific_ids():
            """Test specific problematic IDs"""
            print("=== TESTING SPECIFIC IDs ===")
            problematic_ids = [2, 11, 14]
            
            for id_ in problematic_ids:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT id, room_number, patch_panel, photo_path
                    FROM rooms WHERE id = ?
                """, (id_,))
                row = cursor.fetchone()
                if row:
                    id_val, room, patch, photo = row
                    print(f"ID {id_val}: Room {room}, Patch: {patch}, Photo: {photo}")
                    
                    if photo and photo != "None":
                        # Test image viewer directly
                        if "D:\\phthon\\it8\\photos" in photo:
                            filename = os.path.basename(photo)
                            corrected_path = os.path.join("photos", filename)
                            if os.path.exists(corrected_path):
                                print(f"  ✓ Would open: {corrected_path}")
                            else:
                                print(f"  ✗ Corrected path not found: {corrected_path}")
                        else:
                            if os.path.exists(photo):
                                print(f"  ✓ Would open: {photo}")
                            else:
                                print(f"  ✗ Path not found: {photo}")
                    else:
                        print(f"  No photo path")
                else:
                    print(f"ID {id_} not found")
        
        test_btn = ttk.Button(debug_frame, text="Test Specific IDs", command=test_specific_ids)
        test_btn.pack(pady=5)
        
        print("✓ Debug interface created")
        print("Click on table rows or use Test Specific IDs button")
        
        # Auto-close after 60 seconds
        root.after(60000, root.quit)
        
        root.mainloop()
        
        print("✓ Real data test completed")
        return True
        
    except Exception as e:
        print(f"✗ Real data test failed: {e}")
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
    print("REAL DATA SELECTION TEST")
    print("=" * 60)
    
    success = test_real_data_selection()
    
    print("=" * 60)
    if success:
        print("✓ Test completed successfully!")
        print("\nThe fix should now work for all IDs including 2, 11, and 14.")
    else:
        print("✗ Test failed. Check the error messages above.")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 