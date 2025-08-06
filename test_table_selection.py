#!/usr/bin/env python3
"""
Test script to verify table selection event handling
"""

import tkinter as tk
from tkinter import ttk
import sqlite3
import os
import sys

def test_table_selection_event():
    """Test if table selection event is working"""
    print("Testing table selection event...")
    
    try:
        # Create root window
        root = tk.Tk()
        root.withdraw()
        
        # Create a simple frame
        frame = ttk.Frame(root)
        frame.pack(fill="both", expand=True)
        
        # Create treeview
        tree = ttk.Treeview(frame, columns=("ID", "Room", "Photo"), show="headings")
        tree.heading("ID", text="ID")
        tree.heading("Room", text="Room")
        tree.heading("Photo", text="Photo")
        
        # Add some test data
        test_data = [
            (1, "111", "photos/test_room.jpg"),
            (2, "112", "photos/Screenshot 2024-11-21 172458.png"),
            (3, "121", ""),
        ]
        
        for row in test_data:
            tree.insert("", "end", values=row)
        
        tree.pack(fill="both", expand=True)
        
        # Test event handler
        def on_select(event):
            print("✓ Selection event triggered!")
            selection = tree.selection()
            if selection:
                item = tree.item(selection[0])
                values = item['values']
                print(f"  Selected values: {values}")
                
                # Test photo path extraction
                photo_path = values[2] if len(values) > 2 else ""
                print(f"  Photo path: '{photo_path}'")
                
                if photo_path and photo_path.strip():
                    if os.path.exists(photo_path):
                        print(f"  ✓ Photo file exists: {photo_path}")
                    else:
                        print(f"  ✗ Photo file not found: {photo_path}")
                else:
                    print(f"  No photo path")
        
        # Bind the event
        tree.bind("<<TreeviewSelect>>", on_select)
        
        print("Treeview created with test data")
        print("Click on rows to test selection...")
        
        # Simulate selection after a delay
        def simulate_selection():
            root.after(1000, lambda: tree.selection_set(tree.get_children()[0]))
            root.after(2000, lambda: tree.selection_set(tree.get_children()[1]))
            root.after(3000, lambda: root.quit())
        
        simulate_selection()
        root.mainloop()
        
        print("✓ Table selection test completed")
        return True
        
    except Exception as e:
        print(f"✗ Table selection test failed: {e}")
        return False
    finally:
        try:
            root.destroy()
        except:
            pass

def test_room_entry_integration():
    """Test integration with actual room entry form"""
    print("\nTesting Room Entry Integration...")
    
    try:
        # Import required modules
        from room_entry import RoomEntryForm, TemporaryImageViewer
        import sqlite3
        
        # Create test database connection
        conn = sqlite3.connect(":memory:")
        
        # Create test table
        cursor = conn.cursor()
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
        
        # Insert test data with actual photo paths
        cursor.execute("""
            INSERT INTO rooms VALUES 
            (1, '111', 'SW1', 1, '1', 1, 1, 'photos/test_room.jpg', '1A-01-15'),
            (2, '112', 'SW2', 2, '1', 1, 1, 'photos/Screenshot 2024-11-21 172458.png', '1A-02-20'),
            (3, '121', 'SW3', 3, '1', 2, 1, '', '1B-03-10')
        """)
        conn.commit()
        
        # Create root window
        root = tk.Tk()
        root.withdraw()
        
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
        
        # Test image viewer
        print("Testing image viewer...")
        viewer = form.image_viewer
        
        # Test with actual photo
        test_photo = "photos/test_room.jpg"
        if os.path.exists(test_photo):
            print(f"✓ Test photo exists: {test_photo}")
            viewer.open_image(test_photo, "111")
            print("✓ Image viewer opened photo")
        else:
            print(f"✗ Test photo not found: {test_photo}")
        
        # Test table selection simulation
        print("Testing table selection simulation...")
        if hasattr(form, 'tree') and form.tree.winfo_exists():
            items = form.tree.get_children()
            if items:
                print(f"Found {len(items)} items in table")
                # Simulate selection of first item
                form.tree.selection_set(items[0])
                print("✓ Simulated table selection")
            else:
                print("No items in table")
        
        # Close after delay
        def close_test():
            root.after(5000, lambda: root.quit())
        
        close_test()
        root.mainloop()
        
        print("✓ Room entry integration test completed")
        return True
        
    except Exception as e:
        print(f"✗ Room entry integration test failed: {e}")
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
    """Run all tests"""
    print("=" * 60)
    print("TABLE SELECTION EVENT TEST")
    print("=" * 60)
    
    tests = [
        ("Table Selection Event", test_table_selection_event),
        ("Room Entry Integration", test_room_entry_integration),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        print("-" * 40)
        if test_func():
            passed += 1
        print()
    
    print("=" * 60)
    print(f"RESULTS: {passed}/{total} tests passed")
    
    if passed == total:
        print("✓ All tests passed! Table selection should work.")
        print("\nIf images still don't show:")
        print("1. Check the logs for debug information")
        print("2. Verify photo paths in database")
        print("3. Check if PIL/Pillow is installed")
    else:
        print("✗ Some tests failed. Please check the issues above.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 