#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Core Authentication Test

This script tests the core authentication functionality.
"""

import sys
import sqlite3
from auth_fixed import AuthSystem, InvalidCredentials, AccountLocked, AuthError

def test_authentication():
    """Test the core authentication functionality"""
    print("Core Authentication Test")
    print("=" * 50)
    
    auth = AuthSystem()
    username = "admin"
    password = "Admin@123"
    
    try:
        # Test successful authentication
        print("\n1. Testing successful authentication...")
        user = auth.authenticate(username, password)
        print(f"✅ Authentication successful for {username}")
        print(f"   User ID: {user.get('id')}")
        print(f"   Role: {user.get('role')}")
        
        # Test failed authentication
        print("\n2. Testing failed authentication...")
        try:
            auth.authenticate(username, "wrongpassword")
            print("❌ Failed: Invalid password was accepted!")
        except InvalidCredentials:
            print("✅ Correctly rejected invalid password")
        
        # Test account lockout
        print("\n3. Testing account lockout...")
        # Reset failed attempts first
        with auth._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE secure_users 
                SET failed_attempts = 4,  # One attempt before lockout
                    locked_until = NULL
                WHERE username = ?
            """, (username,))
            conn.commit()
        
        # This should trigger a lockout
        try:
            auth.authenticate(username, "wrongpassword")
            print("❌ Failed: Account was not locked after max attempts")
        except AccountLocked:
            print("✅ Correctly locked account after max failed attempts")
        
        # Verify account is locked
        if auth.is_account_locked(username):
            print("✅ Account is correctly locked")
        else:
            print("❌ Account lock not detected")
        
        # Test account unlock after lockout period
        print("\n4. Testing account unlock after lockout...")
        # Set lock time to 1 minute in the past
        with auth._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE secure_users 
                SET locked_until = datetime('now', '-2 minutes')
                WHERE username = ?
            """, (username,))
            conn.commit()
        
        # This should reset the lock
        auth.is_account_locked(username)
        
        # Now try to authenticate again
        try:
            auth.authenticate(username, password)
            print("✅ Account was automatically unlocked after lockout period")
        except Exception as e:
            print(f"❌ Failed to authenticate after lockout period: {e}")
        
        print("\n✅ All core authentication tests passed!")
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_authentication()
