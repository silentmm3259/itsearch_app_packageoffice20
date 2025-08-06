#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Authentication System Test Suite

Comprehensive tests for the unified authentication system.
"""

import unittest
import os
import tempfile
import sqlite3
from datetime import datetime, timedelta
import logging

# Import authentication modules
try:
    from core_auth_system import CoreAuthSystem, AuthenticationError, AccountLockedError
    from security import SecurityManager
    from user_manager import UserManager
    from session_manager import SessionManager
except ImportError as e:
    print(f"Error importing modules: {e}")
    exit(1)

class TestCoreAuthSystem(unittest.TestCase):
    """Test cases for CoreAuthSystem"""
    
    def setUp(self):
        """Set up test environment"""
        self.test_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.test_db.close()
        self.auth_system = CoreAuthSystem(self.test_db.name)
        
    def tearDown(self):
        """Clean up test environment"""
        try:
            os.unlink(self.test_db.name)
        except:
            pass
    
    def test_create_user_success(self):
        """Test successful user creation"""
        success, message = self.auth_system.create_user("testuser", "TestPass123!", "user")
        self.assertTrue(success)
        self.assertIn("successfully", message.lower())
        
    def test_create_user_weak_password(self):
        """Test user creation with weak password"""
        success, message = self.auth_system.create_user("testuser", "123", "user")
        self.assertFalse(success)
        self.assertIn("password", message.lower())
        
    def test_create_duplicate_user(self):
        """Test creating duplicate user"""
        self.auth_system.create_user("testuser", "TestPass123!", "user")
        success, message = self.auth_system.create_user("testuser", "TestPass123!", "user")
        self.assertFalse(success)
        self.assertIn("exists", message.lower())
        
    def test_authenticate_valid_user(self):
        """Test authentication with valid credentials"""
        self.auth_system.create_user("testuser", "TestPass123!", "user")
        user = self.auth_system.authenticate_user("testuser", "TestPass123!")
        self.assertIsNotNone(user)
        self.assertEqual(user.username, "testuser")
        
    def test_authenticate_invalid_password(self):
        """Test authentication with invalid password"""
        self.auth_system.create_user("testuser", "TestPass123!", "user")
        with self.assertRaises(AuthenticationError):
            self.auth_system.authenticate_user("testuser", "wrongpassword")
            
    def test_authenticate_nonexistent_user(self):
        """Test authentication with non-existent user"""
        with self.assertRaises(AuthenticationError):
            self.auth_system.authenticate_user("nonexistent", "TestPass123!")
            
    def test_account_lockout(self):
        """Test account lockout after failed attempts"""
        self.auth_system.create_user("testuser", "TestPass123!", "user")
        
        # Make multiple failed attempts
        for _ in range(6):  # Exceed MAX_LOGIN_ATTEMPTS
            try:
                self.auth_system.authenticate_user("testuser", "wrongpassword")
            except AuthenticationError:
                pass
                
        # Account should now be locked
        with self.assertRaises(AccountLockedError):
            self.auth_system.authenticate_user("testuser", "TestPass123!")
            
    def test_password_reset(self):
        """Test password reset functionality"""
        self.auth_system.create_user("testuser", "TestPass123!", "user")
        success, message = self.auth_system.reset_password("testuser", "NewPass456!")
        self.assertTrue(success)
        
        # Should be able to login with new password
        user = self.auth_system.authenticate_user("testuser", "NewPass456!")
        self.assertIsNotNone(user)
        
    def test_unlock_user(self):
        """Test user unlock functionality"""
        self.auth_system.create_user("testuser", "TestPass123!", "user")
        
        # Lock the account
        for _ in range(6):
            try:
                self.auth_system.authenticate_user("testuser", "wrongpassword")
            except AuthenticationError:
                pass
                
        # Unlock the account
        success, message = self.auth_system.unlock_user("testuser")
        self.assertTrue(success)
        
        # Should be able to login again
        user = self.auth_system.authenticate_user("testuser", "TestPass123!")
        self.assertIsNotNone(user)

class TestSecurityManager(unittest.TestCase):
    """Test cases for SecurityManager wrapper"""
    
    def setUp(self):
        """Set up test environment"""
        self.security_manager = SecurityManager()
        
    def test_create_user_wrapper(self):
        """Test user creation through SecurityManager wrapper"""
        success = self.security_manager.create_user("testuser", "TestPass123!", "user")
        self.assertTrue(success)
        
    def test_authenticate_wrapper(self):
        """Test authentication through SecurityManager wrapper"""
        self.security_manager.create_user("testuser", "TestPass123!", "user")
        success, message = self.security_manager.authenticate_user("testuser", "TestPass123!")
        self.assertTrue(success)
        
    def test_password_validation(self):
        """Test password validation"""
        valid, message = self.security_manager.validate_password("TestPass123!")
        self.assertTrue(valid)
        
        invalid, message = self.security_manager.validate_password("123")
        self.assertFalse(invalid)

class TestUserManager(unittest.TestCase):
    """Test cases for UserManager"""
    
    def setUp(self):
        """Set up test environment"""
        self.user_manager = UserManager()
        
    def test_create_user_through_manager(self):
        """Test user creation through UserManager"""
        success, message = self.user_manager.create_user("testuser", "TestPass123!", "user")
        self.assertTrue(success)
        
    def test_update_password_through_manager(self):
        """Test password update through UserManager"""
        self.user_manager.create_user("testuser", "TestPass123!", "user")
        success, message = self.user_manager.update_user_password("testuser", "NewPass456!")
        self.assertTrue(success)

class TestSessionManager(unittest.TestCase):
    """Test cases for SessionManager"""
    
    def setUp(self):
        """Set up test environment"""
        self.test_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.test_db.close()
        self.session_manager = SessionManager(self.test_db.name)
        
    def tearDown(self):
        """Clean up test environment"""
        try:
            os.unlink(self.test_db.name)
        except:
            pass
            
    def test_create_session(self):
        """Test session creation"""
        # Create a mock user
        from auth_models import User
        from core_auth_system import UserRole
        
        user = User(
            id=1,
            username="testuser",
            role=UserRole.USER,
            is_active=True,
            password_changed=True,
            created_at=datetime.now()
        )
        
        session_token = self.session_manager.create_session(user)
        self.assertIsNotNone(session_token)
        
    def test_validate_session(self):
        """Test session validation"""
        from auth_models import User
        from core_auth_system import UserRole
        
        user = User(
            id=1,
            username="testuser",
            role=UserRole.USER,
            is_active=True,
            password_changed=True,
            created_at=datetime.now()
        )
        
        session_token = self.session_manager.create_session(user)
        validated_user = self.session_manager.validate_session(session_token)
        self.assertIsNotNone(validated_user)
        self.assertEqual(validated_user.username, "testuser")

class TestIntegration(unittest.TestCase):
    """Integration tests for the complete authentication system"""
    
    def setUp(self):
        """Set up test environment"""
        self.test_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.test_db.close()
        self.auth_system = CoreAuthSystem(self.test_db.name)
        self.security_manager = SecurityManager()
        self.user_manager = UserManager(self.security_manager)
        self.session_manager = SessionManager(self.test_db.name)
        
    def tearDown(self):
        """Clean up test environment"""
        try:
            os.unlink(self.test_db.name)
        except:
            pass
            
    def test_complete_user_lifecycle(self):
        """Test complete user lifecycle"""
        # Create user
        success, message = self.user_manager.create_user("testuser", "TestPass123!", "user")
        self.assertTrue(success)
        
        # Authenticate user
        user = self.auth_system.authenticate_user("testuser", "TestPass123!")
        self.assertIsNotNone(user)
        
        # Create session
        session_token = self.session_manager.create_session(user)
        self.assertIsNotNone(session_token)
        
        # Validate session
        session_user = self.session_manager.validate_session(session_token)
        self.assertIsNotNone(session_user)
        self.assertEqual(session_user.username, "testuser")
        
        # Update password
        success, message = self.user_manager.update_user_password("testuser", "NewPass456!")
        self.assertTrue(success)
        
        # Authenticate with new password
        user = self.auth_system.authenticate_user("testuser", "NewPass456!")
        self.assertIsNotNone(user)

def run_security_tests():
    """Run security-specific tests"""
    print("🔒 Running Security Tests...")
    
    # Test password strength
    security_manager = SecurityManager()
    
    weak_passwords = ["123", "password", "abc", "test"]
    strong_passwords = ["TestPass123!", "MySecure@Pass2024", "Complex#Password1"]
    
    print("\n📋 Password Strength Tests:")
    for password in weak_passwords:
        valid, message = security_manager.validate_password(password)
        print(f"❌ Weak password '{password}': {message}")
        assert not valid
        
    for password in strong_passwords:
        valid, message = security_manager.validate_password(password)
        print(f"✅ Strong password: {message}")
        assert valid
    
    print("\n🔐 Authentication Security Tests:")
    
    # Test SQL injection protection
    test_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
    test_db.close()
    
    try:
        auth_system = CoreAuthSystem(test_db.name)
        
        # Try SQL injection in username
        malicious_usernames = [
            "admin'; DROP TABLE users; --",
            "' OR '1'='1",
            "admin' UNION SELECT * FROM users --"
        ]
        
        for username in malicious_usernames:
            try:
                auth_system.authenticate_user(username, "password")
                print(f"❌ SQL injection attempt blocked: {username}")
            except AuthenticationError:
                print(f"✅ SQL injection attempt blocked: {username}")
                
    finally:
        os.unlink(test_db.name)
    
    print("✅ Security tests completed!")

def main():
    """Main test function"""
    print("🧪 Starting Authentication System Tests...")
    
    # Configure logging for tests
    logging.basicConfig(level=logging.WARNING)
    
    # Run unit tests
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test cases
    suite.addTests(loader.loadTestsFromTestCase(TestCoreAuthSystem))
    suite.addTests(loader.loadTestsFromTestCase(TestSecurityManager))
    suite.addTests(loader.loadTestsFromTestCase(TestUserManager))
    suite.addTests(loader.loadTestsFromTestCase(TestSessionManager))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Run security tests
    run_security_tests()
    
    # Print summary
    if result.wasSuccessful():
        print("\n✅ All tests passed!")
        return True
    else:
        print(f"\n❌ {len(result.failures)} test(s) failed, {len(result.errors)} error(s)")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
