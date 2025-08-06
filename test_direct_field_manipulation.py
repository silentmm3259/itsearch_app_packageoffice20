#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for direct field manipulation system
Tests the new mouse-based field resizing and selection functionality
"""

import tkinter as tk
from tkinter import ttk
import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from itsearch import ITSearchApp

def test_direct_field_manipulation():
    """Test the direct field manipulation system"""
    print("🧪 Testing Direct Field Manipulation System")
    print("=" * 50)
    
    try:
        # Create the main application
        root = tk.Tk()
        root.title("Test Direct Field Manipulation")
        root.geometry("1200x800")
        
        # Create the app instance
        app = ITSearchApp(root)
        
        # Test ROOT user login
        print("1. Testing ROOT user login...")
        app.current_user = "ROOT"
        app.user_role = "ROOT"
        
        # Open room entry form
        print("2. Opening room entry form...")
        app.show_room_entry_form()
        
        # Wait a moment for form to load
        root.after(1000, lambda: test_ui_adjustment_panel(app))
        
        print("3. UI adjustment panel should appear for ROOT user")
        print("4. Test instructions:")
        print("   - Click on any field to select it (blue highlight)")
        print("   - Drag horizontally to resize field width")
        print("   - Drag vertically on table to resize height")
        print("   - Use save/reset buttons to manage settings")
        
        root.mainloop()
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

def test_ui_adjustment_panel(app):
    """Test the UI adjustment panel functionality"""
    try:
        print("5. Testing UI adjustment panel creation...")
        
        # Check if adjustment panel exists
        if hasattr(app, 'ui_adjustment_frame'):
            print("✅ UI adjustment panel created successfully")
            
            # Check if direct manipulation is enabled
            if hasattr(app, 'selected_widget'):
                print("✅ Direct manipulation system initialized")
            else:
                print("❌ Direct manipulation system not initialized")
                
            # Check if widgets are bound for manipulation
            if hasattr(app, 'room_entry_form') and app.room_entry_form:
                widgets = app.get_room_form_widgets()
                if widgets['entries']:
                    print(f"✅ Found {len(widgets['entries'])} entry widgets for manipulation")
                if widgets['labels']:
                    print(f"✅ Found {len(widgets['labels'])} label widgets for manipulation")
                if widgets['treeview']:
                    print("✅ Found treeview widget for manipulation")
                    
        else:
            print("❌ UI adjustment panel not created")
            
    except Exception as e:
        print(f"❌ UI adjustment panel test failed: {e}")

def test_field_selection():
    """Test field selection functionality"""
    print("\n6. Testing field selection...")
    
    try:
        # Create a simple test window
        root = tk.Tk()
        root.title("Field Selection Test")
        root.geometry("400x300")
        
        # Create test widgets
        frame = ttk.Frame(root, padding="10")
        frame.pack(fill="both", expand=True)
        
        # Test entry
        ttk.Label(frame, text="Test Field:").pack(anchor="w")
        entry = ttk.Entry(frame, width=15)
        entry.pack(anchor="w", pady=(0, 10))
        
        # Test label
        label = ttk.Label(frame, text="Test Label")
        label.pack(anchor="w", pady=(0, 10))
        
        # Test combobox
        combo = ttk.Combobox(frame, values=["Option 1", "Option 2", "Option 3"], width=15)
        combo.pack(anchor="w", pady=(0, 10))
        
        # Test treeview
        tree = ttk.Treeview(frame, columns=("col1", "col2"), show="headings", height=5)
        tree.heading("col1", text="Column 1")
        tree.heading("col2", text="Column 2")
        tree.pack(anchor="w", pady=(0, 10))
        
        # Add some test data
        tree.insert("", "end", values=("Row 1", "Data 1"))
        tree.insert("", "end", values=("Row 2", "Data 2"))
        
        # Test selection variables
        selected_widget = None
        selected_widget_type = None
        
        def select_widget(widget, widget_type):
            nonlocal selected_widget, selected_widget_type
            
            # Clear previous selection
            if selected_widget:
                if selected_widget_type in ["Entry", "Combobox"]:
                    selected_widget.configure(style="TEntry")
                elif selected_widget_type == "Label":
                    selected_widget.configure(background="", relief="", borderwidth=0)
                elif selected_widget_type == "Table":
                    selected_widget.configure(style="TTreeview")
            
            # Select new widget
            selected_widget = widget
            selected_widget_type = widget_type
            
            # Highlight selected widget
            if widget_type in ["Entry", "Combobox"]:
                widget.configure(style="Selected.TEntry")
            elif widget_type == "Label":
                widget.configure(background="#E8F4FD", relief="solid", borderwidth=1)
            elif widget_type == "Table":
                widget.configure(style="Selected.Treeview")
            
            print(f"✅ Selected: {widget_type} - {get_widget_name(widget)}")
        
        def get_widget_name(widget):
            """Get widget name for display"""
            if isinstance(widget, ttk.Entry):
                return "Entry Field"
            elif isinstance(widget, ttk.Combobox):
                return "Combobox Field"
            elif isinstance(widget, ttk.Label):
                return "Label"
            elif isinstance(widget, ttk.Treeview):
                return "Table"
            else:
                return "Unknown Widget"
        
        # Bind click events
        entry.bind("<Button-1>", lambda e: select_widget(entry, "Entry"))
        label.bind("<Button-1>", lambda e: select_widget(label, "Label"))
        combo.bind("<Button-1>", lambda e: select_widget(combo, "Combobox"))
        tree.bind("<Button-1>", lambda e: select_widget(tree, "Table"))
        
        # Add instructions
        instruction_label = ttk.Label(
            frame, 
            text="Click on any widget above to test selection\nSelected widgets will be highlighted in blue",
            font=("Segoe UI", 10, "bold"),
            foreground="#2C3E50"
        )
        instruction_label.pack(pady=(20, 0))
        
        print("✅ Field selection test window created")
        print("   - Click on widgets to test selection")
        print("   - Selected widgets should be highlighted")
        
        root.mainloop()
        
    except Exception as e:
        print(f"❌ Field selection test failed: {e}")

if __name__ == "__main__":
    print("🚀 Starting Direct Field Manipulation Tests")
    print("=" * 60)
    
    # Test 1: Main application with direct manipulation
    test_direct_field_manipulation()
    
    # Test 2: Field selection functionality
    test_field_selection()
    
    print("\n✅ All tests completed!")
    print("=" * 60) 