#!/usr/bin/env python3
"""
Test script to verify table selection in main application
"""

import tkinter as tk
from tkinter import ttk
import sqlite3
import os
import sys

def test_main_app_selection():
    """Test table selection in main application context"""
    print("=== TESTING MAIN APP SELECTION ===")
    
    try:
        # Import required modules
        from room_entry import RoomEntryForm
        import sqlite3
        
        # Create test database
        conn = sqlite3.connect(":memory:")
        cursor = conn.cursor()
        
        # Create tables
        cursor.execute("""
            CREATE TABLE rooms (
                id INTEGER PRIMARY KEY,
                room_number TEXT,
                switch_number TEXT,
                port_number INTEGER,
                data_center_number TEXT,
                corridor INTEGER,
                floor INTEGER,
                photo_path TEXT,
                patch_panel TEXT
            )
        """)
        
        cursor.execute("""
            CREATE TABLE datacenters (
                id INTEGER PRIMARY KEY,
                dc_number TEXT,
                switch_number TEXT,
                rack_name TEXT,
                floor INTEGER,
                corridor INTEGER
            )
        """)
        
        # Insert test data
        cursor.execute("""
            INSERT INTO rooms VALUES 
            (1, '111', 'SW1', 1, '1', 1, 1, 'photos/test_room.jpg', '1A-01-15'),
            (2, '112', 'SW2', 2, '1', 1, 1, 'photos/Screenshot 2024-11-21 172458.png', '1A-02-20'),
            (3, '121', 'SW3', 3, '1', 2, 1, '', '1B-03-10')
        """)
        
        cursor.execute("""
            INSERT INTO datacenters VALUES 
            (1, '1', 'SW1', 'A', 1, 1),
            (2, '1', 'SW2', 'A', 1, 1),
            (3, '1', 'SW3', 'B', 1, 2)
        """)
        
        conn.commit()
        
        # Create root window
        root = tk.Tk()
        root.title("Main App Selection Test")
        root.geometry("1000x700")
        
        # Create room entry form
        form = RoomEntryForm(
            root,
            "test.db",
            ("Arial", 12),
            ("Arial", 10, "bold"),
            "en",
            conn
        )
        
        print("✓ Room entry form created")
        
        # Add debug info
        debug_frame = ttk.Frame(root)
        debug_frame.pack(side="bottom", fill="x", padx=10, pady=5)
        
        debug_label = ttk.Label(
            debug_frame,
            text="Click on table rows to test selection. Check console for debug output.",
            font=("Arial", 10)
        )
        debug_label.pack()
        
        # Add manual test button
        def test_selection():
            """Manually test selection"""
            print("=== MANUAL SELECTION TEST ===")
            if hasattr(form, 'tree') and form.tree.winfo_exists():
                items = form.tree.get_children()
                if items:
                    print(f"Found {len(items)} items in table")
                    form.tree.selection_set(items[0])
                    print("Manually selected first item")
                else:
                    print("No items in table")
            else:
                print("Tree not found")
        
        test_btn = ttk.Button(debug_frame, text="Test Selection", command=test_selection)
        test_btn.pack(pady=5)
        
        # Add debug output to on_table_select
        original_on_select = form.on_table_select
        
        def debug_on_select(event=None):
            """Debug version of on_table_select"""
            print("=== DEBUG: on_table_select called ===")
            try:
                original_on_select(event)
                print("✓ Original on_table_select completed successfully")
            except Exception as e:
                print(f"✗ Error in on_table_select: {e}")
                import traceback
                traceback.print_exc()
            print("=== END DEBUG ===")
        
        # Replace the method
        form.on_table_select = debug_on_select
        
        print("✓ Debug version of on_table_select installed")
        print("Click on table rows to test selection...")
        
        # Auto-close after 30 seconds
        root.after(30000, root.quit)
        
        root.mainloop()
        
        print("✓ Main app selection test completed")
        return True
        
    except Exception as e:
        print(f"✗ Main app selection test failed: {e}")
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
    print("MAIN APP SELECTION TEST")
    print("=" * 60)
    
    success = test_main_app_selection()
    
    print("=" * 60)
    if success:
        print("✓ Test completed successfully!")
        print("\nIf selection still doesn't work in the main app:")
        print("1. Check if the form is properly initialized")
        print("2. Verify the tree widget exists and is visible")
        print("3. Check for any error messages in console")
    else:
        print("✗ Test failed. Check the error messages above.")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 