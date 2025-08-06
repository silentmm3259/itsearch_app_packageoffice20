#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Core Authentication System - سیستم احراز هویت یکپارچه

This module consolidates all authentication functionality into a single,
maintainable system with consistent security practices.
"""

import sqlite3
import hashlib
import secrets
import logging
import time
from datetime import datetime, timedelta
from typing import Optional, Tuple, Dict, Any, List
from dataclasses import dataclass
from enum import Enum
import threading
from contextlib import contextmanager

# Configuration
DEFAULT_DB_PATH = 'db/encrypted_data_center.db'
PASSWORD_SALT_LENGTH = 32
HASH_ITERATIONS = 100000
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION_MINUTES = 30

class UserRole(Enum):
    """User roles enumeration"""
    ROOT = "root"
    ADMIN = "admin" 
    USER = "user"

@dataclass
class User:
    """User data class"""
    id: int
    username: str
    role: UserRole
    is_active: bool
    password_changed: bool
    created_at: datetime
    last_login: Optional[datetime] = None

class AuthenticationError(Exception):
    """Authentication related errors"""
    pass

class AccountLockedError(AuthenticationError):
    """Account locked error"""
    pass

class CoreAuthSystem:
    """
    Core Authentication System
    
    Unified system for all authentication operations:
    - User management
    - Password hashing and validation
    - Account security
    - Login attempts tracking
    """
    
    def __init__(self, db_path: str = DEFAULT_DB_PATH):
        """Initialize the core auth system"""
        self.db_path = db_path
        self.logger = self._setup_logger()
        self._lock = threading.Lock()
        self._initialize_database()
        
    def _setup_logger(self) -> logging.Logger:
        """Setup security logger"""
        logger = logging.getLogger('core_auth')
        if not logger.handlers:
            handler = logging.FileHandler('logs/security.log', encoding='utf-8')
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            logger.setLevel(logging.INFO)
        return logger
    
    @contextmanager
    def _get_db_connection(self):
        """Database connection context manager"""
        conn = None
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            yield conn
        except sqlite3.Error as e:
            if conn:
                conn.rollback()
            self.logger.error(f"Database error: {e}")
            raise AuthenticationError(f"Database error: {e}")
        finally:
            if conn:
                conn.close()
    
    def _initialize_database(self):
        """Initialize database tables"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS secure_users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    role TEXT NOT NULL,
                    is_active INTEGER DEFAULT 1,
                    password_changed INTEGER DEFAULT 0,
                    failed_attempts INTEGER DEFAULT 0,
                    locked_until TIMESTAMP NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP NULL
                )
            """)
            
            # Check if login_attempts table exists and has correct structure
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='login_attempts'")
            table_exists = cursor.fetchone()
            
            if table_exists:
                # Check if failure_reason column exists
                cursor.execute("PRAGMA table_info(login_attempts)")
                columns = [column[1] for column in cursor.fetchall()]
                
                if 'failure_reason' not in columns:
                    # Add missing column
                    cursor.execute("ALTER TABLE login_attempts ADD COLUMN failure_reason TEXT")
            else:
                # Create new table
                cursor.execute("""
                    CREATE TABLE login_attempts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT NOT NULL,
                        success INTEGER NOT NULL,
                        attempt_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        ip_address TEXT,
                        failure_reason TEXT
                    )
                """)
            
            conn.commit()
            self._create_default_users()
    
    def _create_default_users(self):
        """Create default system users"""
        default_users = [
            ('ROOT', 'ROOT', UserRole.ROOT),
            ('admin', 'Admin123!', UserRole.ADMIN),
            ('paydar', 'Paydar123!', UserRole.ADMIN)  # Add paydar as default admin user
        ]
        
        for username, password, role in default_users:
            if not self.user_exists(username):
                success, message = self.create_user(username, password, role.value, require_password_change=True)
                if success:
                    print(f"✅ Created default user: {username}")
                else:
                    print(f"❌ Failed to create user {username}: {message}")
    
    def _hash_password(self, password: str, salt: str = None) -> Tuple[str, str]:
        """Hash password with salt"""
        if salt is None:
            salt = secrets.token_hex(PASSWORD_SALT_LENGTH)
        
        hash_obj = hashlib.pbkdf2_hmac(
            'sha256', 
            password.encode('utf-8'), 
            salt.encode('utf-8'), 
            HASH_ITERATIONS
        )
        return hash_obj.hex(), salt
    
    def _verify_password(self, password: str, stored_hash: str, salt: str) -> bool:
        """Verify password against stored hash"""
        hash_obj = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            HASH_ITERATIONS
        )
        return hash_obj.hex() == stored_hash
    
    def _validate_password_strength(self, password: str) -> Tuple[bool, str]:
        """Validate password strength"""
        if len(password) < 6:
            return False, "رمز عبور باید حداقل ۶ کاراکتر باشد"
        
        if len(password) < 8:
            return False, "رمز عبور باید حداقل ۸ کاراکتر باشد"
        
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        
        if not (has_upper and has_lower and has_digit):
            return False, "رمز عبور باید شامل حروف بزرگ، کوچک و عدد باشد"
        
        return True, "رمز عبور معتبر است"
    
    def user_exists(self, username: str) -> bool:
        """Check if user exists (case-insensitive)"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            # Use LOWER() for case-insensitive comparison
            cursor.execute("SELECT id FROM secure_users WHERE LOWER(username) = LOWER(?)", (username,))
            return cursor.fetchone() is not None
    
    def create_user(self, username: str, password: str, role: str = "user", 
                   require_password_change: bool = False) -> Tuple[bool, str]:
        """Create a new user"""
        try:
            with self._lock:
                # Validate input
                if not username or not password:
                    return False, "نام کاربری و رمز عبور الزامی است"
                
                # Check if user exists
                if self.user_exists(username):
                    return False, "کاربر با این نام کاربری قبلاً وجود دارد"
                
                # Validate password
                valid, message = self._validate_password_strength(password)
                if not valid:
                    return False, message
                
                # Hash password
                password_hash, salt = self._hash_password(password)
                
                # Create user
                with self._get_db_connection() as conn:
                    cursor = conn.cursor()
                    cursor.execute("""
                        INSERT INTO secure_users 
                        (username, password_hash, salt, role, password_changed)
                        VALUES (?, ?, ?, ?, ?)
                    """, (username, password_hash, salt, role, 
                         0 if require_password_change else 1))
                    conn.commit()
                
                self.logger.info(f"User created: {username} with role {role}")
                return True, "کاربر با موفقیت ایجاد شد"
                
        except Exception as e:
            self.logger.error(f"Error creating user {username}: {e}")
            return False, f"خطا در ایجاد کاربر: {str(e)}"
    
    def authenticate_user(self, username: str, password: str) -> Optional[User]:
        """Authenticate user - returns User object on success, raises exception on failure"""
        try:
            # Check if account is locked (case-insensitive check)
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT username FROM secure_users WHERE LOWER(username) = LOWER(?)
                """, (username,))
                result = cursor.fetchone()
                
                if not result:
                    self._record_login_attempt(username, False, failure_reason="USER_NOT_FOUND")
                    raise AuthenticationError("نام کاربری یا رمز عبور اشتباه است")
                    
                # Get the actual username from DB to preserve case
                actual_username = result['username']
                
                # Check if account is locked using the actual username
                if self._is_account_locked(actual_username):
                    self._record_login_attempt(actual_username, False, failure_reason="ACCOUNT_LOCKED")
                    raise AccountLockedError("حساب کاربری قفل شده است")
            
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT id, username, password_hash, salt, role, is_active, 
                           password_changed, created_at, last_login
                    FROM secure_users 
                    WHERE username = ?
                """, (actual_username,))
                
                result = cursor.fetchone()
                if not result:
                    self._record_login_attempt(username, False, failure_reason="USER_NOT_FOUND")
                    raise AuthenticationError("نام کاربری یا رمز عبور اشتباه است")
                
                # Verify password
                if not self._verify_password(password, result['password_hash'], result['salt']):
                    self._record_login_attempt(username, False, failure_reason="WRONG_PASSWORD")
                    raise AuthenticationError("نام کاربری یا رمز عبور اشتباه است")
                
                # Check if user is active
                if not result['is_active']:
                    self._record_login_attempt(username, False, failure_reason="ACCOUNT_INACTIVE")
                    raise AuthenticationError("حساب کاربری غیرفعال است")
                
                # Create user object
                user = User(
                    id=result['id'],
                    username=result['username'],
                    role=UserRole(result['role']),
                    is_active=bool(result['is_active']),
                    password_changed=bool(result['password_changed']),
                    created_at=datetime.fromisoformat(result['created_at']),
                    last_login=datetime.fromisoformat(result['last_login']) if result['last_login'] else None
                )
                
                # Record successful login
                self._record_login_attempt(username, True)
                self.logger.info(f"Successful login: {username}")
                
                return user
                
        except (AuthenticationError, AccountLockedError):
            # Re-raise auth exceptions as-is
            raise
        except Exception as e:
            self.logger.error(f"Authentication error for {username}: {e}")
            raise AuthenticationError(f"خطا در احراز هویت: {str(e)}")
    
    def _is_account_locked(self, username: str) -> bool:
        """Check if account is locked"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT locked_until, failed_attempts 
                FROM secure_users 
                WHERE username = ?
            """, (username,))
            
            result = cursor.fetchone()
            if not result:
                return False
            
            locked_until, failed_attempts = result
            
            if locked_until:
                lock_time = datetime.fromisoformat(locked_until)
                if datetime.now() < lock_time:
                    return True
                else:
                    # Unlock account
                    cursor.execute("""
                        UPDATE secure_users 
                        SET locked_until = NULL, failed_attempts = 0 
                        WHERE username = ?
                    """, (username,))
                    conn.commit()
            
            return failed_attempts >= MAX_LOGIN_ATTEMPTS
    
    def _record_login_attempt(self, username: str, success: bool, 
                            ip_address: str = None, failure_reason: str = None):
        """Record login attempt"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            
            # Record attempt
            cursor.execute("""
                INSERT INTO login_attempts 
                (username, success, ip_address, failure_reason)
                VALUES (?, ?, ?, ?)
            """, (username, success, ip_address, failure_reason))
            
            # Update failed attempts counter
            if not success:
                cursor.execute("""
                    UPDATE secure_users 
                    SET failed_attempts = failed_attempts + 1
                    WHERE username = ?
                """, (username,))
                
                # Check if should lock account
                cursor.execute("""
                    SELECT failed_attempts FROM secure_users WHERE username = ?
                """, (username,))
                result = cursor.fetchone()
                
                if result and result[0] >= MAX_LOGIN_ATTEMPTS:
                    lock_until = datetime.now() + timedelta(minutes=LOCKOUT_DURATION_MINUTES)
                    cursor.execute("""
                        UPDATE secure_users 
                        SET locked_until = ?
                        WHERE username = ?
                    """, (lock_until.isoformat(), username))
                    
                    self.logger.warning(f"Account locked: {username}")
            else:
                # Reset failed attempts on successful login
                cursor.execute("""
                    UPDATE secure_users 
                    SET failed_attempts = 0, locked_until = NULL, last_login = CURRENT_TIMESTAMP
                    WHERE username = ?
                """, (username,))
            
            conn.commit()
    
    def reset_password(self, username: str, new_password: str) -> Tuple[bool, str]:
        """Reset user password"""
        try:
            # Validate password
            valid, message = self._validate_password_strength(new_password)
            if not valid:
                return False, message
            
            # Hash new password
            password_hash, salt = self._hash_password(new_password)
            
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE secure_users 
                    SET password_hash = ?, salt = ?, password_changed = 0,
                        failed_attempts = 0, locked_until = NULL
                    WHERE username = ?
                """, (password_hash, salt, username))
                
                if cursor.rowcount == 0:
                    return False, "کاربر یافت نشد"
                
                conn.commit()
            
            self.logger.info(f"Password reset for user: {username}")
            return True, "رمز عبور با موفقیت تغییر یافت"
            
        except Exception as e:
            self.logger.error(f"Error resetting password for {username}: {e}")
            return False, f"خطا در تغییر رمز عبور: {str(e)}"
    
    def get_user_role(self, username: str) -> Optional[str]:
        """Get user role"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT role FROM secure_users WHERE username = ?", (username,))
            result = cursor.fetchone()
            return result['role'] if result else None
    
    def unlock_user(self, username: str) -> Tuple[bool, str]:
        """Unlock user account"""
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE secure_users 
                    SET failed_attempts = 0, locked_until = NULL
                    WHERE username = ?
                """, (username,))
                
                if cursor.rowcount == 0:
                    return False, "کاربر یافت نشد"
                
                conn.commit()
            
            self.logger.info(f"User unlocked: {username}")
            return True, "حساب کاربری با موفقیت باز شد"
            
        except Exception as e:
            self.logger.error(f"Error unlocking user {username}: {e}")
            return False, f"خطا در باز کردن حساب: {str(e)}"

# Global instance
auth_system = CoreAuthSystem()
