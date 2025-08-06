#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for individual field selection and resizing functionality
Tests the new UI adjuster that allows ROOT users to select and resize individual fields
"""

import tkinter as tk
from tkinter import ttk
import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from itsearch import DataCenterApp

def test_individual_field_selection():
    """Test the individual field selection and resizing functionality"""
    print("🧪 Testing Individual Field Selection and Resizing...")
    
    # Create root window
    root = tk.Tk()
    root.title("Test - Individual Field Selection")
    root.geometry("1400x900")
    
    # Create app instance
    app = DataCenterApp(root)
    
    # Simulate ROOT login
    app.current_user = "ROOT"
    
    # Show main frame
    app.show_main_frame()
    
    # Test UI adjuster
    print("📋 Testing Individual Field Selection UI Adjuster...")
    try:
        app.show_ui_adjuster()
        print("✅ Individual Field Selection UI Adjuster activated successfully")
        print("📝 Features to test:")
        print("   • Click on any field (Entry, Label, or Table) to select it")
        print("   • Selected field will be highlighted in blue")
        print("   • Use width slider to change selected field width")
        print("   • Use font slider to change selected field font size")
        print("   • Use table height slider to change table height")
        print("   • Changes apply only to the selected field")
        print("   • Save button saves individual field settings")
        print("   • Reset button restores original field settings")
        print("   • Close button removes the adjustment panel")
        
    except Exception as e:
        print(f"❌ Error activating Individual Field Selection UI Adjuster: {e}")
        import traceback
        traceback.print_exc()
    
    # Start the application
    print("\n🚀 Starting application...")
    print("💡 Instructions:")
    print("   1. Login as ROOT user")
    print("   2. Go to 'ENTER ROOM INFORMATION' menu")
    print("   3. Click '🎨 تنظیم UI' from ROOT menu")
    print("   4. Click on any field to select it (it will turn blue)")
    print("   5. Use the sliders to adjust the selected field:")
    print("      - Width slider: Changes field width")
    print("      - Font slider: Changes font size")
    print("      - Table height slider: Changes table height")
    print("   6. Click on different fields to select them")
    print("   7. Use Save/Reset/Close buttons to manage settings")
    print("   8. Notice that changes apply only to the selected field")
    
    root.mainloop()

if __name__ == "__main__":
    test_individual_field_selection() 