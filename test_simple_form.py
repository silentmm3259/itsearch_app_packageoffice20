#!/usr/bin/env python3
"""
Simple test form to debug visibility issues
"""

import tkinter as tk
from tkinter import ttk
import sqlite3
import os
import sys

def test_simple_form():
    """Test a simple form to debug visibility issues"""
    print("=== TESTING SIMPLE FORM ===")
    
    try:
        # Connect to database
        db_path = os.path.join('db', 'encrypted_data_center.db')
        if not os.path.exists(db_path):
            print(f"Database not found: {db_path}")
            return False
        
        conn = sqlite3.connect(db_path)
        
        # Create root window
        root = tk.Tk()
        root.title("Simple Form Test")
        root.geometry("800x600")
        root.configure(bg="white")
        
        print("✓ Root window created")
        
        # Create main frame
        main_frame = ttk.Frame(root)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        print("✓ Main frame created")
        
        # Create a simple form
        form_frame = ttk.LabelFrame(main_frame, text="Simple Test Form", padding=10)
        form_frame.pack(fill="x", padx=10, pady=10)
        
        print("✓ Form frame created")
        
        # Add a simple label and entry
        ttk.Label(form_frame, text="Test Field:").pack(anchor="w", pady=5)
        test_entry = ttk.Entry(form_frame, width=30)
        test_entry.pack(anchor="w", pady=5)
        test_entry.insert(0, "This is a test entry")
        
        print("✓ Test field created")
        
        # Add a button
        test_button = ttk.Button(form_frame, text="Test Button", command=lambda: print("Button clicked!"))
        test_button.pack(pady=10)
        
        print("✓ Test button created")
        
        # Add info label
        info_label = ttk.Label(
            main_frame,
            text="If you can see this form, the basic layout is working.\nCheck if the test field and button are visible.",
            font=("Arial", 12),
            foreground="blue"
        )
        info_label.pack(pady=20)
        
        print("✓ Info label created")
        
        # Add debug info
        debug_frame = ttk.Frame(main_frame)
        debug_frame.pack(fill="x", pady=10)
        
        debug_label = ttk.Label(
            debug_frame,
            text="Debug Info:\n- Form frame created\n- Test field added\n- Button added\n- All elements should be visible",
            font=("Arial", 10),
            foreground="green"
        )
        debug_label.pack()
        
        print("✓ Debug info added")
        
        # Test the form
        print("✓ Simple form test completed")
        print("Check if you can see:")
        print("- The form frame with title 'Simple Test Form'")
        print("- A label 'Test Field:'")
        print("- An entry field with text 'This is a test entry'")
        print("- A button labeled 'Test Button'")
        print("- Blue info text")
        print("- Green debug info")
        
        # Auto-close after 60 seconds
        root.after(60000, root.quit)
        
        root.mainloop()
        
        print("✓ Simple form test window closed")
        return True
        
    except Exception as e:
        print(f"✗ Simple form test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        try:
            conn.close()
        except:
            pass

def main():
    """Run the simple form test"""
    print("=" * 60)
    print("SIMPLE FORM TEST")
    print("=" * 60)
    
    success = test_simple_form()
    
    print("=" * 60)
    if success:
        print("✅ Simple form test completed successfully!")
        print("\nIf you could see the form elements, the basic layout is working.")
        print("The issue might be in the complex form creation.")
    else:
        print("✗ Simple form test failed.")
    
    return success

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 