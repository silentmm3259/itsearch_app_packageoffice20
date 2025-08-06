#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for mouse-based UI adjuster functionality
Tests the new interactive UI adjuster with drag and drop capabilities
"""

import tkinter as tk
from tkinter import ttk
import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from itsearch import DataCenterApp

def test_mouse_ui_adjuster():
    """Test the mouse-based UI adjuster functionality"""
    print("🧪 Testing Mouse-Based UI Adjuster...")
    
    # Create root window
    root = tk.Tk()
    root.title("Test - Mouse-Based UI Adjuster")
    root.geometry("1400x900")
    
    # Create app instance
    app = DataCenterApp(root)
    
    # Simulate ROOT login
    app.current_user = "ROOT"
    
    # Show main frame
    app.show_main_frame()
    
    # Test UI adjuster
    print("📋 Testing Mouse-Based UI Adjuster activation...")
    try:
        app.show_ui_adjuster()
        print("✅ Mouse-Based UI Adjuster activated successfully")
        print("📝 Interactive Features to test:")
        print("   • Click and drag on spacing canvas to change field spacing")
        print("   • Click and drag on width canvas to change field widths")
        print("   • Click and drag on font canvas to change font sizes")
        print("   • Click and drag on table canvas to change table height")
        print("   • Visual feedback shows current values in real-time")
        print("   • Changes are applied immediately to the form")
        print("   • Save button saves settings to ui_settings.json")
        print("   • Reset button restores default settings")
        print("   • Close button removes the adjustment panel")
        
    except Exception as e:
        print(f"❌ Error activating Mouse-Based UI Adjuster: {e}")
        import traceback
        traceback.print_exc()
    
    # Start the application
    print("\n🚀 Starting application...")
    print("💡 Instructions:")
    print("   1. Login as ROOT user")
    print("   2. Go to 'ENTER ROOM INFORMATION' menu")
    print("   3. Click '🎨 تنظیم UI' from ROOT menu")
    print("   4. Click and drag on the canvas areas to adjust:")
    print("      - Spacing: Drag left/right to change field spacing")
    print("      - Width: Drag left/right to change field widths")
    print("      - Font: Drag left/right to change font sizes")
    print("      - Table: Drag left/right to change table height")
    print("   5. Watch real-time changes in the form below")
    print("   6. Use Save/Reset/Close buttons to manage settings")
    
    root.mainloop()

if __name__ == "__main__":
    test_mouse_ui_adjuster() 