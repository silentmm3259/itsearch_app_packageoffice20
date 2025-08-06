#!/usr/bin/env python3
"""
Quick test for table selection
"""

import tkinter as tk
from tkinter import ttk
import os

def quick_test():
    """Quick test for table selection"""
    print("=== QUICK TABLE SELECTION TEST ===")
    
    # Create window
    root = tk.Tk()
    root.title("Quick Test")
    root.geometry("600x400")
    
    # Create treeview
    tree = ttk.Treeview(root, columns=("ID", "Room", "Photo"), show="headings")
    tree.heading("ID", text="ID")
    tree.heading("Room", text="Room")
    tree.heading("Photo", text="Photo")
    
    # Add test data
    test_data = [
        (1, "111", "photos/test_room.jpg"),
        (2, "112", "photos/Screenshot 2024-11-21 172458.png"),
    ]
    
    for row in test_data:
        tree.insert("", "end", values=row)
    
    tree.pack(fill="both", expand=True, padx=10, pady=10)
    
    # Test selection handler
    def on_select(event):
        print("✓ Selection event triggered!")
        selection = tree.selection()
        if selection:
            item = tree.item(selection[0])
            values = item['values']
            print(f"  Selected: {values}")
            
            # Test photo path
            photo_path = values[2]
            if photo_path and os.path.exists(photo_path):
                print(f"  ✓ Photo exists: {photo_path}")
                # Try to open image viewer
                try:
                    from room_entry import TemporaryImageViewer
                    viewer = TemporaryImageViewer()
                    viewer.open_image(photo_path, values[1])
                    print(f"  ✓ Image viewer opened for room {values[1]}")
                except Exception as e:
                    print(f"  ✗ Failed to open image viewer: {e}")
            else:
                print(f"  ✗ Photo not found: {photo_path}")
    
    # Bind event
    tree.bind("<<TreeviewSelect>>", on_select)
    
    # Add test button
    def test_click():
        print("=== MANUAL TEST ===")
        items = tree.get_children()
        if items:
            tree.selection_set(items[0])
            print("Manually selected first item")
    
    btn = ttk.Button(root, text="Test Selection", command=test_click)
    btn.pack(pady=10)
    
    print("Click on table rows or use Test Selection button")
    print("Check console for output")
    
    # Auto-close after 15 seconds
    root.after(15000, root.quit)
    root.mainloop()
    
    print("=== TEST COMPLETED ===")

if __name__ == "__main__":
    quick_test() 