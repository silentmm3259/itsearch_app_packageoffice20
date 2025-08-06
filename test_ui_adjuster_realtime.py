#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script for real-time UI adjuster functionality
Tests the new UI adjuster that shows changes directly in the selected menu
"""

import tkinter as tk
from tkinter import ttk
import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from itsearch import DataCenterApp

def test_ui_adjuster_realtime():
    """Test the real-time UI adjuster functionality"""
    print("🧪 Testing Real-time UI Adjuster...")
    
    # Create root window
    root = tk.Tk()
    root.title("Test - Real-time UI Adjuster")
    root.geometry("1200x800")
    
    # Create app instance
    app = DataCenterApp(root)
    
    # Simulate ROOT login
    app.current_user = "ROOT"
    
    # Show main frame
    app.show_main_frame()
    
    # Test UI adjuster
    print("📋 Testing UI Adjuster activation...")
    try:
        app.show_ui_adjuster()
        print("✅ UI Adjuster activated successfully")
        print("📝 Features to test:")
        print("   • Spacing slider should change field spacing in real-time")
        print("   • Field width slider should change input field widths")
        print("   • Table height slider should change table height")
        print("   • Font size slider should change font sizes")
        print("   • Save button should save settings to ui_settings.json")
        print("   • Reset button should restore default settings")
        print("   • Close button should remove the adjustment panel")
        
    except Exception as e:
        print(f"❌ Error activating UI Adjuster: {e}")
        import traceback
        traceback.print_exc()
    
    # Start the application
    print("\n🚀 Starting application...")
    print("💡 Instructions:")
    print("   1. Login as ROOT user")
    print("   2. Go to 'ENTER ROOM INFORMATION' menu")
    print("   3. Click '🎨 تنظیم UI' from ROOT menu")
    print("   4. Adjust the sliders to see real-time changes")
    print("   5. Use Save/Reset/Close buttons to test functionality")
    
    root.mainloop()

if __name__ == "__main__":
    test_ui_adjuster_realtime() 