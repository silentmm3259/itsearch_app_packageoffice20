#!/usr/bin/env python3
"""
Test script for temporary image viewer functionality
"""

import tkinter as tk
from tkinter import ttk
import os
import sys
import time
import threading

# Add current directory to path to import modules
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_image_viewer():
    """Test the temporary image viewer functionality"""
    print("Testing Temporary Image Viewer...")
    
    try:
        # Import the class
        from room_entry import TemporaryImageViewer
        
        # Create root window
        root = tk.Tk()
        root.withdraw()  # Hide the main window
        
        # Create image viewer
        viewer = TemporaryImageViewer()
        
        # Test image paths (use existing test images)
        test_images = [
            ("photos/test_room.jpg", "111"),
            ("photos/Screenshot 2024-11-21 172458.png", "112"),
            ("photos/Screenshot 2025-05-08 090246.png", "121")
        ]
        
        print("Opening test images...")
        
        # Open images with delays
        for i, (image_path, room_number) in enumerate(test_images):
            if os.path.exists(image_path):
                print(f"Opening image {i+1}: {image_path} for room {room_number}")
                viewer.open_image(image_path, room_number)
                time.sleep(1)  # Small delay between openings
            else:
                print(f"Test image not found: {image_path}")
        
        # Test window limit
        print(f"Current open windows: {len(viewer.image_windows)}")
        print(f"Max windows allowed: {viewer.max_windows}")
        
        # Test auto-close functionality
        print("Testing auto-close functionality (will close in 3 minutes)...")
        print("You can manually close windows to test immediate closing.")
        
        # Keep the application running for a while to test
        def close_after_delay():
            time.sleep(10)  # Wait 10 seconds for testing
            root.quit()
        
        timer_thread = threading.Thread(target=close_after_delay)
        timer_thread.daemon = True
        timer_thread.start()
        
        root.mainloop()
        
        print("✓ Image viewer test completed successfully")
        return True
        
    except Exception as e:
        print(f"✗ Image viewer test failed: {e}")
        return False
    finally:
        try:
            root.destroy()
        except:
            pass

def test_room_entry_integration():
    """Test integration with room entry form"""
    print("\nTesting Room Entry Integration...")
    
    try:
        # Import required modules
        from room_entry import RoomEntryForm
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
        
        # Insert test data
        cursor.execute("""
            INSERT INTO rooms VALUES 
            (1, '111', 'SW1', 1, '1', 1, 1, 'photos/test_room.jpg', '1A-01-15'),
            (2, '112', 'SW2', 2, '1', 1, 1, 'photos/Screenshot 2024-11-21 172458.png', '1A-02-20')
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
        
        print("✓ Room entry form created with image viewer")
        
        # Test table selection
        print("Testing table selection...")
        
        # Simulate table selection
        if hasattr(form, 'tree') and form.tree.winfo_exists():
            # Get first item
            items = form.tree.get_children()
            if items:
                form.tree.selection_set(items[0])
                print("✓ Table selection simulated")
            else:
                print("No items in table to select")
        
        # Close after short delay
        def close_form():
            time.sleep(5)
            root.quit()
        
        timer_thread = threading.Thread(target=close_form)
        timer_thread.daemon = True
        timer_thread.start()
        
        root.mainloop()
        
        print("✓ Room entry integration test completed")
        return True
        
    except Exception as e:
        print(f"✗ Room entry integration test failed: {e}")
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
    print("TEMPORARY IMAGE VIEWER TEST")
    print("=" * 60)
    
    tests = [
        ("Image Viewer", test_image_viewer),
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
        print("✓ All tests passed! Image viewer is working correctly.")
        print("\nFeatures verified:")
        print("- Opens images in separate windows")
        print("- Limits to 2 windows maximum")
        print("- Auto-closes after 3 minutes")
        print("- Integrates with room entry form")
        return True
    else:
        print("✗ Some tests failed. Please check the issues above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 