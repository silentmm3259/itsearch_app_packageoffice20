"""
Authentication and authorization module

This module provides authentication, authorization, and session management functionality.
"""

import hashlib
import hmac
import secrets
import time
import jwt
from datetime import datetime, timedelta
from typing import Optional, Tuple, Dict, Any
from dataclasses import dataclass
from enum import Enum

from ..core.config import config, log_security_event
from ..core.database import db_manager

class UserRole(Enum):
    """User role enumeration"""
    ROOT = "root"
    ADMIN = "admin"
    USER = "user"
    GUEST = "guest"

@dataclass
class UserSession:
    """User session data"""
    user_id: int
    username: str
    role: UserRole
    created_at: datetime
    expires_at: datetime
    ip_address: str
    user_agent: str

class SecurityManager:
    """
    Security manager for authentication and authorization
    
    This class handles user authentication, password management,
    session management, and security policies.
    """
    
    def __init__(self, secret_key: str = None):
        """
        Initialize security manager
        
        Args:
            secret_key: Secret key for JWT tokens (defaults to config)
        """
        self.secret_key = secret_key or "your-secret-key-change-this-in-production"
        self.logger = config.logger
        
        # Security settings from config
        self.min_password_length = config.security.min_password_length
        self.require_uppercase = config.security.require_uppercase
        self.require_lowercase = config.security.require_lowercase
        self.require_digits = config.security.require_digits
        self.require_special_chars = config.security.require_special_chars
        self.max_login_attempts = config.security.max_login_attempts
        self.lockout_minutes = config.security.lockout_minutes
        self.session_timeout_minutes = config.security.session_timeout_minutes
    
    def create_user(self, username: str, password: str, role: str = "user", 
                   created_by: str = "system") -> Tuple[bool, str]:
        """
        Create a new user
        
        Args:
            username: Username
            password: Plain text password
            role: User role
            created_by: Who created this user
            
        Returns:
            Tuple of (success, message)
        """
        try:
            # Validate input
            if not username or not password:
                return False, "نام کاربری و رمز عبور الزامی است"
            
            # Check if user exists
            existing_user = db_manager.execute_query(
                "SELECT id FROM users WHERE username = ?", (username,)
            )
            if existing_user:
                return False, "کاربر با این نام کاربری قبلاً وجود دارد"
            
            # Validate password strength
            password_valid, password_msg = self._validate_password_strength(password)
            if not password_valid:
                return False, password_msg
            
            # Hash password
            password_hash = self._hash_password(password)
            
            # Create user
            db_manager.execute_update("""
                INSERT INTO users (username, password_hash, role, created_by, created_at)
                VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            """, (username, password_hash, role, created_by))
            
            # Log security event
            log_security_event("user_created", username, {
                "role": role,
                "created_by": created_by
            })
            
            return True, "کاربر با موفقیت ایجاد شد"
            
        except Exception as e:
            self.logger.error(f"Error creating user: {e}")
            return False, f"خطا در ایجاد کاربر: {str(e)}"
    
    def authenticate_user(self, username: str, password: str, 
                        ip_address: str = "", user_agent: str = "") -> Tuple[bool, str]:
        """
        Authenticate a user
        
        Args:
            username: Username
            password: Plain text password
            ip_address: IP address of the user
            user_agent: User agent string
            
        Returns:
            Tuple of (success, message)
        """
        try:
            # Check if account is locked
            is_locked, locked_until = self._is_account_locked(username)
            if is_locked:
                return False, f"حساب کاربری قفل شده است. تا {locked_until} صبر کنید"
            
            # Get user from database
            users = db_manager.execute_query(
                "SELECT * FROM users WHERE username = ? AND is_active = 1", (username,)
            )
            
            if not users:
                self._record_login_attempt(username, False, ip_address, user_agent)
                return False, "نام کاربری یا رمز عبور اشتباه است"
            
            user = users[0]
            
            # Verify password
            if not self._verify_password(password, user['password_hash']):
                self._record_login_attempt(username, False, ip_address, user_agent)
                return False, "نام کاربری یا رمز عبور اشتباه است"
            
            # Check if password change is required
            if user.get('require_password_change', False):
                return False, "تغییر رمز عبور الزامی است"
            
            # Reset failed attempts on successful login
            self._reset_login_attempts(username)
            
            # Update last login
            db_manager.execute_update(
                "UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?",
                (user['id'],)
            )
            
            # Record successful login
            self._record_login_attempt(username, True, ip_address, user_agent)
            
            # Log security event
            log_security_event("login_success", username, {
                "ip_address": ip_address,
                "user_agent": user_agent
            })
            
            return True, "ورود موفقیت‌آمیز"
            
        except Exception as e:
            self.logger.error(f"Authentication error: {e}")
            return False, f"خطا در احراز هویت: {str(e)}"
    
    def _validate_password_strength(self, password: str) -> Tuple[bool, str]:
        """Validate password strength"""
        if len(password) < self.min_password_length:
            return False, f"رمز عبور باید حداقل {self.min_password_length} کاراکتر باشد"
        
        if self.require_uppercase and not any(c.isupper() for c in password):
            return False, "رمز عبور باید شامل حروف بزرگ باشد"
        
        if self.require_lowercase and not any(c.islower() for c in password):
            return False, "رمز عبور باید شامل حروف کوچک باشد"
        
        if self.require_digits and not any(c.isdigit() for c in password):
            return False, "رمز عبور باید شامل اعداد باشد"
        
        if self.require_special_chars and not any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
            return False, "رمز عبور باید شامل کاراکترهای خاص باشد"
        
        return True, "رمز عبور معتبر است"
    
    def _hash_password(self, password: str) -> str:
        """Hash password using bcrypt-like method"""
        salt = secrets.token_hex(16)
        hash_obj = hashlib.pbkdf2_hmac(
            'sha256', 
            password.encode('utf-8'), 
            salt.encode('utf-8'), 
            config.security.hash_iterations
        )
        return f"{salt}${hash_obj.hex()}"
    
    def _verify_password(self, password: str, stored_hash: str) -> bool:
        """Verify password against stored hash"""
        try:
            salt, hash_hex = stored_hash.split('$', 1)
            hash_obj = hashlib.pbkdf2_hmac(
                'sha256',
                password.encode('utf-8'),
                salt.encode('utf-8'),
                config.security.hash_iterations
            )
            return hmac.compare_digest(hash_obj.hex(), hash_hex)
        except Exception:
            return False
    
    def _is_account_locked(self, username: str) -> Tuple[bool, Optional[datetime]]:
        """Check if account is locked due to too many failed attempts"""
        try:
            users = db_manager.execute_query(
                "SELECT failed_attempts, locked_until FROM users WHERE username = ?",
                (username,)
            )
            
            if not users:
                return False, None
            
            user = users[0]
            failed_attempts = user.get('failed_attempts', 0)
            locked_until = user.get('locked_until')
            
            if failed_attempts >= self.max_login_attempts and locked_until:
                locked_time = datetime.fromisoformat(locked_until)
                if datetime.now() < locked_time:
                    return True, locked_time
            
            return False, None
            
        except Exception as e:
            self.logger.error(f"Error checking account lock: {e}")
            return False, None
    
    def _record_login_attempt(self, username: str, success: bool, 
                            ip_address: str = "", user_agent: str = ""):
        """Record login attempt"""
        try:
            db_manager.execute_update("""
                INSERT INTO login_attempts (username, success, ip_address, user_agent)
                VALUES (?, ?, ?, ?)
            """, (username, success, ip_address, user_agent))
            
            if not success:
                # Update failed attempts count
                db_manager.execute_update("""
                    UPDATE users 
                    SET failed_attempts = failed_attempts + 1
                    WHERE username = ?
                """, (username,))
                
                # Check if account should be locked
                users = db_manager.execute_query(
                    "SELECT failed_attempts FROM users WHERE username = ?", (username,)
                )
                if users and users[0]['failed_attempts'] >= self.max_login_attempts:
                    lock_until = datetime.now() + timedelta(minutes=self.lockout_minutes)
                    db_manager.execute_update("""
                        UPDATE users 
                        SET locked_until = ? 
                        WHERE username = ?
                    """, (lock_until.isoformat(), username))
                    
        except Exception as e:
            self.logger.error(f"Error recording login attempt: {e}")
    
    def _reset_login_attempts(self, username: str):
        """Reset failed login attempts"""
        try:
            db_manager.execute_update("""
                UPDATE users 
                SET failed_attempts = 0, locked_until = NULL
                WHERE username = ?
            """, (username,))
        except Exception as e:
            self.logger.error(f"Error resetting login attempts: {e}")
    
    def get_user_role(self, username: str) -> Optional[str]:
        """Get user role"""
        try:
            users = db_manager.execute_query(
                "SELECT role FROM users WHERE username = ? AND is_active = 1",
                (username,)
            )
            return users[0]['role'] if users else None
        except Exception as e:
            self.logger.error(f"Error getting user role: {e}")
            return None
    
    def create_session(self, username: str, ip_address: str = "", 
                      user_agent: str = "") -> Optional[str]:
        """Create a new user session"""
        try:
            users = db_manager.execute_query(
                "SELECT id, role FROM users WHERE username = ? AND is_active = 1",
                (username,)
            )
            
            if not users:
                return None
            
            user = users[0]
            expires_at = datetime.now() + timedelta(minutes=self.session_timeout_minutes)
            
            # Create JWT token
            payload = {
                'user_id': user['id'],
                'username': username,
                'role': user['role'],
                'exp': expires_at.timestamp(),
                'iat': datetime.now().timestamp()
            }
            
            token = jwt.encode(payload, self.secret_key, algorithm='HS256')
            return token
            
        except Exception as e:
            self.logger.error(f"Error creating session: {e}")
            return None
    
    def validate_session(self, token: str) -> Optional[Dict[str, Any]]:
        """Validate session token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=['HS256'])
            
            # Check if user still exists and is active
            users = db_manager.execute_query(
                "SELECT id, username, role FROM users WHERE id = ? AND is_active = 1",
                (payload['user_id'],)
            )
            
            if not users:
                return None
            
            return {
                'user_id': payload['user_id'],
                'username': payload['username'],
                'role': payload['role']
            }
            
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
        except Exception as e:
            self.logger.error(f"Error validating session: {e}")
            return None

# Global security manager instance
security_manager = SecurityManager() 