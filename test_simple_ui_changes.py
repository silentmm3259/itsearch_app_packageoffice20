#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple test script to verify UI changes are being applied
"""

import tkinter as tk
from tkinter import ttk
import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_simple_ui_changes():
    """Test simple UI changes to verify functionality"""
    print("🧪 Testing Simple UI Changes...")
    
    # Create root window
    root = tk.Tk()
    root.title("Test - Simple UI Changes")
    root.geometry("800x600")
    
    # Create a simple form to test
    main_frame = ttk.Frame(root, padding="10")
    main_frame.pack(fill="both", expand=True)
    
    # Create test entries
    entries = {}
    labels = []
    
    # Test form fields
    fields = ["نام", "نام خانوادگی", "شماره تلفن", "ایمیل"]
    
    for i, field in enumerate(fields):
        # Label
        label = ttk.Label(main_frame, text=field, font=("Segoe UI", 10, "bold"))
        label.grid(row=i, column=0, padx=1, pady=2, sticky="w")
        labels.append(label)
        
        # Entry
        entry = ttk.Entry(main_frame, width=8, font=("Segoe UI", 10))
        entry.grid(row=i, column=1, padx=1, pady=2, sticky="w")
        entries[field] = entry
    
    # Create test table
    tree_frame = ttk.Frame(main_frame)
    tree_frame.grid(row=len(fields), column=0, columnspan=2, pady=10, sticky="ew")
    
    tree = ttk.Treeview(tree_frame, columns=("نام", "نام خانوادگی"), show="headings", height=12)
    tree.heading("نام", text="نام")
    tree.heading("نام خانوادگی", text="نام خانوادگی")
    tree.pack(fill="both", expand=True)
    
    # Add some test data
    tree.insert("", "end", values=("احمد", "محمدی"))
    tree.insert("", "end", values=("فاطمه", "احمدی"))
    
    # Create control panel
    control_frame = ttk.LabelFrame(main_frame, text="🎨 تنظیمات UI", padding="10")
    control_frame.grid(row=len(fields)+1, column=0, columnspan=2, pady=10, sticky="ew")
    
    # Spacing control
    spacing_frame = ttk.Frame(control_frame)
    spacing_frame.pack(side="left", padx=(0, 20))
    
    ttk.Label(spacing_frame, text="فاصله:", font=("Segoe UI", 9, "bold")).pack(side="left")
    
    spacing_var = tk.IntVar(value=1)
    spacing_scale = ttk.Scale(spacing_frame, from_=0, to=15, variable=spacing_var, orient="horizontal", length=100)
    spacing_scale.pack(side="left", padx=(5, 5))
    
    spacing_label = ttk.Label(spacing_frame, text="1px", font=("Segoe UI", 9))
    spacing_label.pack(side="left")
    
    def update_spacing(value):
        spacing = int(float(value))
        spacing_label.configure(text=f"{spacing}px")
        
        # Update all grid widgets
        for label in labels:
            label.grid_configure(padx=spacing)
        for entry in entries.values():
            entry.grid_configure(padx=spacing)
        
        print(f"✅ Spacing updated to {spacing}px")
    
    spacing_scale.configure(command=update_spacing)
    
    # Width control
    width_frame = ttk.Frame(control_frame)
    width_frame.pack(side="left", padx=(0, 20))
    
    ttk.Label(width_frame, text="عرض فیلد:", font=("Segoe UI", 9, "bold")).pack(side="left")
    
    width_var = tk.IntVar(value=8)
    width_scale = ttk.Scale(width_frame, from_=5, to=15, variable=width_var, orient="horizontal", length=100)
    width_scale.pack(side="left", padx=(5, 5))
    
    width_label = ttk.Label(width_frame, text="8", font=("Segoe UI", 9))
    width_label.pack(side="left")
    
    def update_width(value):
        width = int(float(value))
        width_label.configure(text=f"{width}")
        
        # Update all entries
        for entry in entries.values():
            entry.configure(width=width)
        
        print(f"✅ Field width updated to {width}")
    
    width_scale.configure(command=update_width)
    
    # Font size control
    font_frame = ttk.Frame(control_frame)
    font_frame.pack(side="left", padx=(0, 20))
    
    ttk.Label(font_frame, text="اندازه فونت:", font=("Segoe UI", 9, "bold")).pack(side="left")
    
    font_var = tk.IntVar(value=10)
    font_scale = ttk.Scale(font_frame, from_=8, to=14, variable=font_var, orient="horizontal", length=100)
    font_scale.pack(side="left", padx=(5, 5))
    
    font_label = ttk.Label(font_frame, text="10pt", font=("Segoe UI", 9))
    font_label.pack(side="left")
    
    def update_font(value):
        font_size = int(float(value))
        font_label.configure(text=f"{font_size}pt")
        
        # Update fonts
        new_font = ("Segoe UI", font_size, "bold")
        new_font_normal = ("Segoe UI", font_size)
        
        for label in labels:
            label.configure(font=new_font)
        for entry in entries.values():
            entry.configure(font=new_font_normal)
        
        print(f"✅ Font size updated to {font_size}pt")
    
    font_scale.configure(command=update_font)
    
    # Table height control
    table_frame = ttk.Frame(control_frame)
    table_frame.pack(side="left", padx=(0, 20))
    
    ttk.Label(table_frame, text="ارتفاع جدول:", font=("Segoe UI", 9, "bold")).pack(side="left")
    
    table_var = tk.IntVar(value=12)
    table_scale = ttk.Scale(table_frame, from_=8, to=20, variable=table_var, orient="horizontal", length=100)
    table_scale.pack(side="left", padx=(5, 5))
    
    table_label = ttk.Label(table_frame, text="12", font=("Segoe UI", 9))
    table_label.pack(side="left")
    
    def update_table(value):
        height = int(float(value))
        table_label.configure(text=f"{height}")
        
        # Update table height
        tree.configure(height=height)
        
        print(f"✅ Table height updated to {height}")
    
    table_scale.configure(command=update_table)
    
    # Action buttons
    button_frame = ttk.Frame(control_frame)
    button_frame.pack(side="right")
    
    def reset_all():
        spacing_var.set(1)
        width_var.set(8)
        font_var.set(10)
        table_var.set(12)
        update_spacing(1)
        update_width(8)
        update_font(10)
        update_table(12)
        print("✅ All settings reset to default")
    
    def save_settings():
        settings = {
            "spacing": spacing_var.get(),
            "width": width_var.get(),
            "font_size": font_var.get(),
            "table_height": table_var.get()
        }
        print(f"✅ Settings saved: {settings}")
    
    ttk.Button(button_frame, text="🔄 بازنشانی", command=reset_all).pack(side="left", padx=(0, 10))
    ttk.Button(button_frame, text="💾 ذخیره", command=save_settings).pack(side="left")
    
    print("🚀 Test application started!")
    print("💡 Try adjusting the sliders to see real-time changes:")
    print("   • Spacing slider changes field spacing")
    print("   • Width slider changes field widths")
    print("   • Font slider changes font sizes")
    print("   • Table slider changes table height")
    
    root.mainloop()

if __name__ == "__main__":
    test_simple_ui_changes() 