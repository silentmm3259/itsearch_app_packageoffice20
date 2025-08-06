#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Password Hashing

This script tests the password hashing and verification logic.
"""

import hashlib
import secrets
import binascii
from auth import AuthSystem

# Initialize auth system
auth_system = AuthSystem()

def test_password_hashing():
    """Test password hashing and verification"""
    print("Testing password hashing and verification...")
    print("-" * 60)
    
    # Test password
    password = "Test@123"
    print(f"Original password: {password}")
    
    # Hash the password
    hashed_pw, salt = auth_system._hash_password(password)
    print(f"Hashed password: {hashed_pw[:20]}...")
    print(f"Salt: {salt.hex()[:20]}...")
    
    # Verify the password
    is_valid = auth_system._verify_password(password, hashed_pw, salt)
    print(f"Password verification: {'SUCCESS' if is_valid else 'FAILED'}")
    
    # Test with wrong password
    wrong_password = "WrongPassword123"
    is_valid = auth_system._verify_password(wrong_password, hashed_pw, salt)
    print(f"Wrong password test: {'FAILED (expected)' if not is_valid else 'SUCCESS (unexpected)'}")
    
    print("\nTesting with database...")
    print("-" * 60)
    
    # Test with a test user
    test_username = "testuser"
    test_password = "Test@123"
    
    # Get the user from the database
    user = auth_system.get_user(test_username)
    if not user:
        print(f"User '{test_username}' not found in the database.")
        return
    
    print(f"Found user: {user['username']}")
    print(f"Stored hash: {user['password_hash'][:20]}...")
    print(f"Stored salt: {user['salt'][:20]}..."
          if user['salt'] and len(user['salt']) > 20 
          else "No salt found!")
    
    # Try to verify the password
    if not user['salt']:
        print("Error: No salt found for the user!")
        return
    
    try:
        salt_bytes = binascii.unhexlify(user['salt'])
        is_valid = auth_system._verify_password(
            test_password, 
            user['password_hash'], 
            salt_bytes
        )
        print(f"Password verification: {'SUCCESS' if is_valid else 'FAILED'}")
    except Exception as e:
        print(f"Error during verification: {e}")

if __name__ == "__main__":
    test_password_hashing()
