"""
Root User Management Module

This module provides functionality for managing the root user account,
including password reset and account unlocking operations.

This module has been updated to use the SecurityManager for all security-related operations.
"""

import logging
import sqlite3
import secrets
import hashlib
from datetime import datetime
from typing import Tuple, Optional

# Import security module
from security import SecurityManager, SecurityError, AuthenticationError, AccountLockedError

# Import configuration
from config import (
    DB_NAME, DEFAULT_ADMIN_USERNAME, DEFAULT_ADMIN_PASSWORD,
    PASSWORD_SALT_LENGTH, HASH_ITERATIONS, logger
)

class RootManagementError(Exception):
    """Base exception for root management operations."""
    pass

class RootManager:
    """
    A class to manage root user operations including password reset and account unlocking.
    
    This class now uses the SecurityManager for all security operations.
    """
    
    def __init__(self, db_path: str = DB_NAME):
        """
        Initialize the RootManager with the database path.
        
        Args:
            db_path: Path to the SQLite database file.
        """
        self.db_path = db_path
        self.logger = logging.getLogger("root_manager")
        self.security_manager = SecurityManager(db_path)
        self._ensure_root_user_exists()
    
    def _get_db_connection(self):
        """Create and return a database connection."""
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            return conn
        except sqlite3.Error as e:
            self.logger.error(f"Database connection error: {e}")
            raise RootManagementError("Failed to connect to the database.")
    
    def _ensure_root_user_exists(self) -> None:
        """Ensure the root user exists in the database."""
        try:
            conn = self._get_db_connection()
            cursor = conn.cursor()
            
            # Check if root user exists in secure_users
            cursor.execute(
                "SELECT username FROM secure_users WHERE username = ?", 
                (DEFAULT_ADMIN_USERNAME,)
            )
            
            if not cursor.fetchone():
                # Create root user if it doesn't exist using SecurityManager
                success, message = self.security_manager.create_user(
                    username=DEFAULT_ADMIN_USERNAME,
                    password=DEFAULT_ADMIN_PASSWORD,
                    role='admin',
                    created_by='system',
                    require_password_change=True
                )
                
                if success:
                    self.logger.info("Root user created successfully using SecurityManager.")
                else:
                    self.logger.error(f"Failed to create root user: {message}")
                    raise RootManagementError(f"Failed to create root user: {message}")
            
            conn.close()
            
        except sqlite3.Error as e:
            self.logger.error(f"Error ensuring root user exists: {e}")
            raise RootManagementError("Failed to verify or create root user.")
    
    def _hash_password(self, password: str, salt: Optional[str] = None) -> Tuple[str, str]:
        """
        Hash a password with a given or new salt.
        
        Args:
            password: The password to hash.
            salt: Optional salt. If not provided, a new one will be generated.
            
        Returns:
            A tuple of (hashed_password, salt)
        """
        if salt is None:
            salt = secrets.token_hex(PASSWORD_SALT_LENGTH // 2)
        
        # Use PBKDF2 for password hashing
        hash_obj = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            HASH_ITERATIONS
        )
        
        return hash_obj.hex(), salt
    
    def reset_root_password(
        self, 
        new_password: Optional[str] = None, 
        force_change: bool = True
    ) -> Tuple[bool, str]:
        """
        Reset the root user's password using SecurityManager.
        
        Args:
            new_password: The new password. If None, a default will be used.
            force_change: Whether to force password change on next login.
            
        Returns:
            A tuple of (success, message)
        """
        if new_password is None:
            new_password = DEFAULT_ADMIN_PASSWORD
            self.logger.warning("Using default password for root user. It's recommended to set a custom password.")
        
        try:
            # Use SecurityManager to update the password
            success, message = self.security_manager.update_password_and_mark_changed(
                username=DEFAULT_ADMIN_USERNAME,
                new_password=new_password,
                current_password=None,  # Don't require current password for root reset
                require_current=False,  # Don't require current password for root reset
                changed_by='system'
            )
            
            if success:
                self.logger.info("Root password reset successfully using SecurityManager.")
                return True, "Root password has been reset successfully."
            else:
                self.logger.error(f"Failed to reset root password: {message}")
                return False, f"Failed to reset password: {message}"
            
        except Exception as e:
            self.logger.error(f"Error resetting root password: {e}")
            return False, f"Failed to reset root password: {str(e)}"
    
    def unlock_root_account(self) -> Tuple[bool, str]:
        """
        Unlock the root user account if it's locked using SecurityManager.
        
        Returns:
            A tuple of (success, message)
        """
        try:
            # Check if account is actually locked
            is_locked, _ = self.security_manager._is_account_locked(DEFAULT_ADMIN_USERNAME)
            
            if not is_locked:
                self.logger.info("Root account is not locked")
                return True, "Root account is not locked."
                
            # Reset login attempts
            conn = self._get_db_connection()
            cursor = conn.cursor()
            
            # Reset login attempts and unlock the account
            cursor.execute("""
                UPDATE secure_users 
                SET failed_login_attempts = 0, 
                    account_locked_until = NULL,
                    is_active = 1
                WHERE username = ?
            """, (DEFAULT_ADMIN_USERNAME,))
            
            # Clear any login attempt records
            cursor.execute("""
                DELETE FROM login_attempts 
                WHERE username = ?
            """, (DEFAULT_ADMIN_USERNAME,))
            
            # Log the unlock event
            cursor.execute("""
                INSERT INTO audit_log (
                    event_type, username, details
                ) VALUES (?, ?, ?)
            """, (
                'account_unlocked',
                DEFAULT_ADMIN_USERNAME,
                'Account unlocked by system administrator'
            ))
            
            conn.commit()
            
            if cursor.rowcount > 0:
                self.logger.info("Root account unlocked successfully using SecurityManager.")
                return True, "Root account has been unlocked successfully."
            else:
                return False, "Root account is already unlocked or does not exist."
                
        except Exception as e:
            self.logger.error(f"Error unlocking root account: {e}")
            return False, f"Failed to unlock root account: {str(e)}"
        finally:
            if 'conn' in locals():
                conn.close()

def reset_root_password():
    """
    Command-line interface for resetting the root password.
    This is the main entry point for the reset_root_password.py script.
    """
    import argparse
    import getpass
    
    # Set up argument parsing
    parser = argparse.ArgumentParser(description='Reset the root user password.')
    parser.add_argument('--password', '-p', help='New password (if not provided, will prompt)')
    parser.add_argument('--no-force', action='store_true', 
                       help='Do not force password change on next login')
    
    args = parser.parse_args()
    
    try:
        # Get password if not provided
        password = args.password
        if not password:
            while True:
                password = getpass.getpass("Enter new password: ")
                confirm = getpass.getpass("Confirm new password: ")
                if password == confirm:
                    break
                print("Passwords do not match. Please try again.")
        
        # Initialize security manager to check password strength
        security_manager = SecurityManager()
        is_strong, message = security_manager._is_password_strong(password)
        if not is_strong:
            print(f"\nخطا: {message}")
            return 1
        
        # Reset the password
        manager = RootManager()
        success, message = manager.reset_root_password(
            password, 
            force_change=not args.no_force
        )
        
        if success:
            print("\nعملیات با موفقیت انجام شد:")
            print(f"- نام کاربری: {DEFAULT_ADMIN_USERNAME}")
            print("\nلطفاً پس از ورود، رمز عبور را تغییر دهید.")
        else:
            print(f"\nخطا: {message}")
            return 1
            
    except Exception as e:
        print(f"\nخطای غیرمنتظره: {str(e)}")
        return 1
    
    return 0

if __name__ == "__main__":
    import sys
    sys.exit(reset_root_password())
