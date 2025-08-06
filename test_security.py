#!/usr/bin/env python3
"""
Test script to debug security module issues
"""

import tkinter as tk
from tkinter import messagebox

def test_security():
    """Test security functionality"""
    try:
        # Import security module
        from security import SecurityManager
        print("✓ SecurityManager imported successfully")
        
        # Create security manager
        sm = SecurityManager()
        print("✓ SecurityManager created successfully")
        
        # Test authentication
        result = sm.authenticate_user('root', 'Root@1360')
        print(f"✓ Root authentication: {result}")
        
        result = sm.authenticate_user('admin', 'Admin123!')
        print(f"✓ Admin authentication: {result}")
        
        result = sm.authenticate_user('user', 'User123!')
        print(f"✓ User authentication: {result}")
        
        # Test user roles
        role = sm.get_user_role('root')
        print(f"✓ Root role: {role}")
        
        role = sm.get_user_role('admin')
        print(f"✓ Admin role: {role}")
        
        role = sm.get_user_role('user')
        print(f"✓ User role: {role}")
        
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_itsearch():
    """Test itsearch module"""
    try:
        # Import itsearch
        import itsearch
        print(f"✓ SECURITY_ENABLED: {itsearch.SECURITY_ENABLED}")
        
        # Create root window
        root = tk.Tk()
        root.withdraw()  # Hide the window
        
        # Create app
        app = itsearch.DataCenterApp(root)
        print(f"✓ App created successfully")
        print(f"✓ Has security_manager: {hasattr(app, 'security_manager')}")
        
        if hasattr(app, 'security_manager'):
            # Test authentication through app
            result = app.security_manager.authenticate_user('root', 'Root@1360')
            print(f"✓ App security authentication: {result}")
        
        root.destroy()
        return True
        
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

if __name__ == "__main__":
    print("Testing Security Module...")
    print("=" * 50)
    
    security_ok = test_security()
    print()
    
    print("Testing ITSearch Module...")
    print("=" * 50)
    
    itsearch_ok = test_itsearch()
    print()
    
    if security_ok and itsearch_ok:
        print("✓ All tests passed!")
    else:
        print("✗ Some tests failed!") 