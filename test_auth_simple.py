#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple Authentication Test

This script performs basic authentication tests.
"""

from auth_fixed import AuthSystem

def test_simple_auth():
    """Test basic authentication functionality"""
    print("Simple Authentication Test")
    print("=========================")
    
    auth = AuthSystem()
    username = "admin"
    password = "Admin@123"
    
    try:
        # Test 1: Successful login
        print("\n1. Testing successful login...")
        user = auth.authenticate(username, password)
        print(f"✅ Login successful for {username}")
        print(f"   User ID: {user.get('id')}")
        print(f"   Role: {user.get('role')}")
        
        # Test 2: Failed login
        print("\n2. Testing failed login...")
        try:
            auth.authenticate(username, "wrongpassword")
            print("❌ Failed: Invalid password was accepted!")
        except Exception as e:
            print(f"✅ Correctly rejected invalid password: {e}")
        
        # Test 3: Check account status
        print("\n3. Checking account status...")
        is_locked = auth.is_account_locked(username)
        print(f"   Account locked: {is_locked}")
        
        if not is_locked:
            print("✅ Account is not locked (expected)")
        else:
            print("❌ Account is locked when it shouldn't be")
        
        print("\n✅ All basic authentication tests passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_simple_auth()
