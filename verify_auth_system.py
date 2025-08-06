#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Authentication System Verification

This script performs a comprehensive verification of the authentication system.
"""

import sys
import sqlite3
from auth_fixed import AuthSystem, InvalidCredentials, AccountLocked, AuthError
from enhanced_logging import log_security_event

def print_section(title):
    """Print a section header"""
    print(f"\n{title}")
    print("-" * len(title))

def verify_admin_credentials():
    """Verify admin credentials are working"""
    print_section("Verifying Admin Authentication")
    auth = AuthSystem()
    username = "admin"
    password = "Admin@123"
    try:
        print(f"Attempting to authenticate user: {username}")
        user = auth.authenticate(username, password)
        print("✅ Authentication SUCCESSFUL")
        print(f"User ID: {user.get('id')}")
        print(f"Role: {user.get('role')}")
        print(f"Active: {bool(user.get('is_active', 0))}")
        log_security_event("login_success", username)
        return True
    except InvalidCredentials:
        print("❌ ERROR: Invalid credentials")
        log_security_event("login_failed", username)
    except AccountLocked as e:
        print(f"❌ ERROR: Account is locked until {e.locked_until}")
        log_security_event("account_locked", username)
    except AuthError as e:
        print(f"❌ AUTH ERROR: {e}")
    except Exception as e:
        print(f"❌ UNEXPECTED ERROR: {e}")
    return False

def check_database_connection():
    """Verify database connection and tables"""
    print_section("Checking Database Connection")
    try:
        with sqlite3.connect('db/encrypted_data_center.db') as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT name FROM sqlite_master 
                WHERE type='table' AND name='secure_users'
            """)
            if not cursor.fetchone():
                print("❌ ERROR: secure_users table not found")
                return False
            print("✅ Database connection successful")
            print("✅ secure_users table exists")
            cursor.execute("SELECT * FROM secure_users WHERE username = 'admin'")
            admin = cursor.fetchone()
            if not admin:
                print("❌ ERROR: Admin user not found in database")
                return False
            print(f"✅ Admin user exists (ID: {admin[0]}, Username: {admin[1]})")
            return True
    except sqlite3.Error as e:
        print(f"❌ DATABASE ERROR: {e}")
        return False

def run_security_checks():
    """Run security-related checks"""
    print_section("Running Security Checks")
    issues_found = 0
    auth = AuthSystem()
    try:
        try:
            auth.authenticate("admin", "")
            print("❌ SECURITY ISSUE: Empty password accepted!")
            issues_found += 1
        except (InvalidCredentials, AccountLocked, AuthError):
            print("✅ Empty password correctly rejected")
        try:
            auth.authenticate("admin", "wrongpassword123")
            print("❌ SECURITY ISSUE: Invalid password accepted!")
            issues_found += 1
        except (InvalidCredentials, AccountLocked, AuthError):
            print("✅ Invalid password correctly rejected")
        if not auth.is_account_locked("admin"):
            print("✅ Account not locked (expected)")
        else:
            print("❌ Account is locked when it shouldn't be")
            issues_found += 1
        for _ in range(5):
            try:
                auth.authenticate("admin", "wrongpass")
            except InvalidCredentials:
                pass
        if auth.is_account_locked("admin"):
            print("✅ Account locked after 5 attempts")
        else:
            print("❌ SECURITY ISSUE: Account not locked after 5 attempts")
            issues_found += 1
        if issues_found == 0:
            print("✅ All security checks passed")
            return True
        print(f"❌ Found {issues_found} security issues that need attention")
        return False
    except Exception as e:
        print(f"❌ ERROR during security checks: {e}")
        return False

def main():
    """Main function"""
    print("\n" + "=" * 50)
    print("AUTHENTICATION SYSTEM VERIFICATION")
    print("=" * 50)
    all_checks_passed = True
    if not check_database_connection():
        all_checks_passed = False
    if not verify_admin_credentials():
        all_checks_passed = False
    if not run_security_checks():
        all_checks_passed = False
    print("\n" + "=" * 50)
    if all_checks_passed:
        print("✅ VERIFICATION COMPLETE: All checks passed successfully!")
        print("The authentication system is working correctly.")
    else:
        print("❌ VERIFICATION FAILED: Some checks did not pass.")
        print("Please review the error messages above and address the issues.")
    print("=" * 50 + "\n")
    return 0 if all_checks_passed else 1

if __name__ == "__main__":
    sys.exit(main())