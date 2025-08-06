#!/usr/bin/env python3
"""
Test script to verify menu functionality
"""

import tkinter as tk
from tkinter import messagebox

def test_menu():
    """Test menu functionality"""
    try:
        # Import and create app
        import itsearch
        
        # Create root window
        root = tk.Tk()
        root.withdraw()  # Hide the window
        
        # Create app
        app = itsearch.DataCenterApp(root)
        
        # Set user role to ROOT for testing
        app.current_user = "root"
        app.current_user_role = "ROOT"
        
        # Show main frame
        app.show_main_frame()
        
        # Check if menu exists
        if hasattr(app, 'menu_button') and app.menu_button:
            print("✓ Menu button created successfully")
            
            # Check if menu has items
            menu = app.menu_button.cget('menu')
            if menu:
                menu_items = menu.index('end')
                print(f"✓ Menu has {menu_items} items")
                
                # List menu items
                for i in range(menu_items + 1):
                    try:
                        item_label = menu.entrycget(i, 'label')
                        print(f"  - {item_label}")
                    except:
                        pass
            else:
                print("✗ Menu has no items")
        else:
            print("✗ Menu button not found")
        
        root.destroy()
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

if __name__ == "__main__":
    print("Testing Menu Functionality...")
    print("=" * 50)
    
    success = test_menu()
    
    if success:
        print("\n✓ Menu test completed successfully!")
    else:
        print("\n✗ Menu test failed!") 