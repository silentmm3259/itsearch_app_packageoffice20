#!/usr/bin/env python3
"""
Debug script for table selection event
"""

import tkinter as tk
from tkinter import ttk
import sqlite3
import os

def debug_table_selection():
    """Debug table selection event"""
    print("=== DEBUG TABLE SELECTION ===")
    
    # Create root window
    root = tk.Tk()
    root.title("Debug Table Selection")
    root.geometry("800x600")
    
    # Create frame
    frame = ttk.Frame(root)
    frame.pack(fill="both", expand=True, padx=10, pady=10)
    
    # Create treeview
    columns = ("ID", "Room", "Switch", "Port", "DC", "Corridor", "Floor", "Photo", "Patch")
    tree = ttk.Treeview(frame, columns=columns, show="headings", height=10)
    
    # Configure columns
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=80, anchor="center")
    
    # Add test data
    test_data = [
        (1, "111", "SW1", 1, "1", 1, 1, "photos/test_room.jpg", "1A-01-15"),
        (2, "112", "SW2", 2, "1", 1, 1, "photos/Screenshot 2024-11-21 172458.png", "1A-02-20"),
        (3, "121", "SW3", 3, "1", 2, 1, "", "1B-03-10"),
    ]
    
    for row in test_data:
        tree.insert("", "end", values=row)
    
    tree.pack(side="left", fill="both", expand=True)
    
    # Add scrollbar
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    scrollbar.pack(side="right", fill="y")
    tree.configure(yscrollcommand=scrollbar.set)
    
    # Debug info label
    info_label = ttk.Label(root, text="Click on table rows to test selection", font=("Arial", 12))
    info_label.pack(pady=10)
    
    # Debug output label
    debug_label = ttk.Label(root, text="Debug output will appear here", font=("Arial", 10))
    debug_label.pack(pady=10)
    
    def on_select(event):
        """Debug selection event"""
        print("=== SELECTION EVENT TRIGGERED ===")
        
        selection = tree.selection()
        print(f"Selection: {selection}")
        
        if selection:
            item = tree.item(selection[0])
            values = item['values']
            print(f"Values: {values}")
            
            # Extract photo path (index 7)
            photo_path = values[7] if len(values) > 7 else ""
            room_number = values[1] if len(values) > 1 else ""
            
            print(f"Room: {room_number}")
            print(f"Photo path: '{photo_path}'")
            
            # Check if file exists
            if photo_path and photo_path.strip():
                exists = os.path.exists(photo_path)
                print(f"File exists: {exists}")
                
                if exists:
                    print(f"✓ Photo file found: {photo_path}")
                    # Try to open image viewer
                    try:
                        from room_entry import TemporaryImageViewer
                        viewer = TemporaryImageViewer()
                        viewer.open_image(photo_path, room_number)
                        print(f"✓ Image viewer opened for room {room_number}")
                    except Exception as e:
                        print(f"✗ Failed to open image viewer: {e}")
                else:
                    print(f"✗ Photo file not found: {photo_path}")
            else:
                print("No photo path")
            
            # Update debug label
            debug_text = f"Selected: Room {room_number}, Photo: {photo_path}"
            debug_label.config(text=debug_text)
        
        print("=== END SELECTION EVENT ===")
    
    # Bind the event
    tree.bind("<<TreeviewSelect>>", on_select)
    
    # Add manual test button
    def test_selection():
        """Manually test selection"""
        print("=== MANUAL SELECTION TEST ===")
        items = tree.get_children()
        if items:
            tree.selection_set(items[0])
            print("Manually selected first item")
    
    test_btn = ttk.Button(root, text="Test Selection", command=test_selection)
    test_btn.pack(pady=5)
    
    print("Debug window created. Click on table rows or use Test Selection button.")
    print("Check console for debug output.")
    
    root.mainloop()

if __name__ == "__main__":
    debug_table_selection() 