#!/usr/bin/env python3
"""
Debug script for room entry form
"""

import tkinter as tk
from tkinter import ttk
import sqlite3
import os
import sys

def test_room_entry_debug():
    """Test room entry form with debug output"""
    print("=== ROOM ENTRY DEBUG TEST ===")
    
    try:
        # Import room entry form
        from room_entry import RoomEntryForm
        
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
        root.title("Room Entry Debug Test")
        root.geometry("1200x800")
        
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
        
        # Add debug frame
        debug_frame = ttk.Frame(root)
        debug_frame.pack(side="bottom", fill="x", padx=10, pady=5)
        
        debug_label = ttk.Label(
            debug_frame,
            text="Debug: Click on table rows or use Test Image Viewer button",
            font=("Arial", 10)
        )
        debug_label.pack()
        
        # Add test buttons
        button_frame = ttk.Frame(debug_frame)
        button_frame.pack(pady=5)
        
        def test_image_viewer():
            """Test image viewer"""
            print("=== TESTING IMAGE VIEWER ===")
            form.test_image_viewer()
        
        def test_table_selection():
            """Test table selection"""
            print("=== TESTING TABLE SELECTION ===")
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
        
        def check_tree_binding():
            """Check if tree has proper binding"""
            print("=== CHECKING TREE BINDING ===")
            if hasattr(form, 'tree') and form.tree.winfo_exists():
                bindings = form.tree.bind()
                print(f"Tree bindings: {bindings}")
                
                # Check if our event is bound
                if "<<TreeviewSelect>>" in bindings:
                    print("✓ TreeviewSelect event is bound")
                else:
                    print("✗ TreeviewSelect event is NOT bound")
            else:
                print("Tree not found")
        
        # Create buttons
        ttk.Button(button_frame, text="Test Image Viewer", command=test_image_viewer).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Test Selection", command=test_table_selection).pack(side="left", padx=5)
        ttk.Button(button_frame, text="Check Binding", command=check_tree_binding).pack(side="left", padx=5)
        
        print("✓ Debug interface created")
        print("Use buttons to test functionality...")
        
        # Auto-close after 60 seconds
        root.after(60000, root.quit)
        
        root.mainloop()
        
        print("✓ Room entry debug test completed")
        return True
        
    except Exception as e:
        print(f"✗ Room entry debug test failed: {e}")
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
    """Run the debug test"""
    print("=" * 60)
    print("ROOM ENTRY DEBUG TEST")
    print("=" * 60)
    
    success = test_room_entry_debug()
    
    print("=" * 60)
    if success:
        print("✓ Debug test completed!")
        print("\nCheck the console output for debug information.")
    else:
        print("✗ Debug test failed. Check the error messages above.")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 