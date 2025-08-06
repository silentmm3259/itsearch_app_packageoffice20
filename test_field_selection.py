#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for field selection debugging
"""

import tkinter as tk
from tkinter import ttk
import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_field_selection():
    """Test field selection functionality"""
    print("🧪 Testing Field Selection System")
    print("=" * 40)
    
    try:
        # Create a simple test window
        root = tk.Tk()
        root.title("Field Selection Test")
        root.geometry("500x400")
        
        # Create main frame
        main_frame = ttk.Frame(root, padding="20")
        main_frame.pack(fill="both", expand=True)
        
        # Create test form
        form_frame = ttk.LabelFrame(main_frame, text="فرم تست", padding="10")
        form_frame.pack(fill="x", pady=(0, 20))
        
        # Test entries
        ttk.Label(form_frame, text="نام اتاق:").grid(row=0, column=0, sticky="w", padx=(0, 10), pady=5)
        room_entry = ttk.Entry(form_frame, width=15)
        room_entry.grid(row=0, column=1, sticky="w", pady=5)
        
        ttk.Label(form_frame, text="طبقه:").grid(row=1, column=0, sticky="w", padx=(0, 10), pady=5)
        floor_entry = ttk.Entry(form_frame, width=15)
        floor_entry.grid(row=1, column=1, sticky="w", pady=5)
        
        ttk.Label(form_frame, text="مرکز داده:").grid(row=2, column=0, sticky="w", padx=(0, 10), pady=5)
        dc_combo = ttk.Combobox(form_frame, values=["DC1", "DC2", "DC3"], width=15)
        dc_combo.grid(row=2, column=1, sticky="w", pady=5)
        
        # Test treeview
        ttk.Label(form_frame, text="جدول نتایج:").grid(row=3, column=0, sticky="w", padx=(0, 10), pady=(10, 5))
        tree = ttk.Treeview(form_frame, columns=("col1", "col2"), show="headings", height=5)
        tree.heading("col1", text="ستون 1")
        tree.heading("col2", text="ستون 2")
        tree.grid(row=3, column=1, sticky="ew", pady=(10, 5))
        
        # Add some test data
        tree.insert("", "end", values=("ردیف 1", "داده 1"))
        tree.insert("", "end", values=("ردیف 2", "داده 2"))
        
        # Configure grid weights
        form_frame.grid_columnconfigure(1, weight=1)
        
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
            
            # Update status
            status_label.configure(
                text=f"فیلد انتخاب‌شده: {get_widget_name(widget)} ({widget_type})",
                foreground="#27AE60"
            )
            
            print(f"✅ Selected: {widget_type} - {get_widget_name(widget)}")
        
        def get_widget_name(widget):
            """Get widget name for display"""
            if isinstance(widget, ttk.Entry):
                return "فیلد ورودی"
            elif isinstance(widget, ttk.Combobox):
                return "فیلد انتخاب"
            elif isinstance(widget, ttk.Label):
                return "برچسب"
            elif isinstance(widget, ttk.Treeview):
                return "جدول"
            else:
                return "Unknown Widget"
        
        # Bind click events
        room_entry.bind("<Button-1>", lambda e: select_widget(room_entry, "Entry"))
        floor_entry.bind("<Button-1>", lambda e: select_widget(floor_entry, "Entry"))
        dc_combo.bind("<Button-1>", lambda e: select_widget(dc_combo, "Combobox"))
        tree.bind("<Button-1>", lambda e: select_widget(tree, "Table"))
        
        # Bind label clicks
        for label in form_frame.winfo_children():
            if isinstance(label, ttk.Label):
                label.bind("<Button-1>", lambda e, w=label: select_widget(w, "Label"))
        
        # Status frame
        status_frame = ttk.LabelFrame(main_frame, text="وضعیت", padding="5")
        status_frame.pack(fill="x", pady=(0, 10))
        
        status_label = ttk.Label(
            status_frame, 
            text="هیچ فیلدی انتخاب نشده است", 
            font=("Segoe UI", 9, "bold"),
            foreground="#E74C3C"
        )
        status_label.pack()
        
        # Instructions
        instruction_frame = ttk.LabelFrame(main_frame, text="دستورالعمل", padding="5")
        instruction_frame.pack(fill="x")
        
        instruction_text = """
        برای تست انتخاب فیلدها:
        1. روی هر فیلد ورودی کلیک کنید
        2. روی هر برچسب کلیک کنید  
        3. روی جدول کلیک کنید
        4. فیلد انتخاب‌شده با رنگ آبی برجسته می‌شود
        """
        
        instruction_label = ttk.Label(
            instruction_frame, 
            text=instruction_text, 
            font=("Segoe UI", 9),
            foreground="#2C3E50",
            justify="left"
        )
        instruction_label.pack(anchor="w")
        
        print("✅ Test window created")
        print("   - Click on widgets to test selection")
        print("   - Selected widgets should be highlighted")
        
        root.mainloop()
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_field_selection() 