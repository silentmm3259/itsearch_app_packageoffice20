"""
Security Module for ITSearch Application

This module provides a secure wrapper around the core authentication system.
All hardcoded credentials have been removed for security.
"""

import logging
from typing import Tuple, Optional, Dict, Any
from auth_fixed import auth_system, AuthError, AccountLocked as AccountLockedError

class SecurityManager:
    """Security manager wrapper for the core authentication system"""
    
    def __init__(self):
        self.logger = logging.getLogger('security')
        self.core_auth = auth_system
        
    def create_user(self, username: str, password: str, role: str = "user") -> Tuple[bool, str]:
        """Create a user using the core authentication system"""
        try:
            if self.core_auth:
                # Simulate user creation (actual hashing done in auth_system)
                with sqlite3.connect('db/encrypted_data_center.db') as conn:
                    cursor = conn.cursor()
                    cursor.execute("SELECT username FROM secure_users WHERE username = ?", (username,))
                    if cursor.fetchone():
                        return False, "User already exists"
                    key, salt = self.core_auth._hash_password(password)
                    cursor.execute("""
                        INSERT INTO secure_users (username, password_hash, salt, role)
                        VALUES (?, ?, ?, ?)
                    """, (username, key.hex(), salt.hex(), role))
                    conn.commit()
                self.logger.info(f"User created successfully: {username} with role {role}")
                return True, "User created successfully"
            return False, "Core authentication system not available"
        except Exception as e:
            self.logger.error(f"Error creating user: {e}")
            return False, str(e)
    
    def authenticate_user(self, username: str, password: str) -> Tuple[bool, str]:
        """Authenticate user using the core authentication system"""
        try:
            if self.core_auth:
                try:
                    user = self.core_auth.authenticate(username, password)
                    self.logger.info(f"Successful authentication for user: {username}")
                    return True, "ورود موفقیت‌آمیز"
                except AccountLockedError:
                    self.logger.warning(f"Account locked for user: {username}")
                    return False, "حساب کاربری قفل شده است"
                except AuthError as e:
                    self.logger.warning(f"Authentication error for user {username}: {e}")
                    return False, str(e)
            return False, "سیستم احراز هویت در دسترس نیست"
        except Exception as e:
            self.logger.error(f"Authentication error: {e}")
            return False, f"خطا در احراز هویت: {str(e)}"
    
    def get_user_role(self, username: str) -> Optional[str]:
        """Get user role from the core authentication system"""
        try:
            if self.core_auth:
                with sqlite3.connect('db/encrypted_data_center.db') as conn:
                    cursor = conn.cursor()
                    cursor.execute("SELECT role FROM secure_users WHERE username = ?", (username,))
                    result = cursor.fetchone()
                    return result[0] if result else None
            return None
        except Exception as e:
            self.logger.error(f"Error getting user role: {e}")
            return None
    
    def hash_password(self, password: str, salt: str = None) -> Tuple[str, str]:
        """Hash password using the core authentication system"""
        try:
            if self.core_auth:
                key, salt = self.core_auth._hash_password(password, salt and bytes.fromhex(salt))
                return key.hex(), salt.hex()
            return "", ""
        except Exception as e:
            self.logger.error(f"Error hashing password: {e}")
            raise
    
    def verify_password(self, password: str, stored_hash: str, salt: str) -> bool:
        """Verify password using the core authentication system"""
        try:
            if self.core_auth:
                return self.core_auth._verify_password(password, stored_hash, salt)
            return False
        except Exception as e:
            self.logger.error(f"Error verifying password: {e}")
            return False
    
    def reset_password(self, username: str, new_password: str) -> Tuple[bool, str]:
        """Reset user password"""
        try:
            if self.core_auth:
                key, salt = self.core_auth._hash_password(new_password)
                with sqlite3.connect('db/encrypted_data_center.db') as conn:
                    cursor = conn.cursor()
                    cursor.execute("""
                        UPDATE secure_users SET password_hash = ?, salt = ? WHERE username = ?
                    """, (key.hex(), salt.hex(), username))
                    if cursor.rowcount > 0:
                        conn.commit()
                        return True, "رمز عبور با موفقیت تغییر یافت"
                    return False, "کاربر یافت نشد"
            return False, "سیستم احراز هویت در دسترس نیست"
        except Exception as e:
            self.logger.error(f"Error resetting password: {e}")
            return False, f"خطا در تغییر رمز عبور: {str(e)}"
    
    def unlock_user(self, username: str) -> Tuple[bool, str]:
        """Unlock user account"""
        try:
            if self.core_auth:
                with sqlite3.connect('db/encrypted_data_center.db') as conn:
                    cursor = conn.cursor()
                    cursor.execute("""
                        UPDATE secure_users SET failed_attempts = 0, locked_until = NULL WHERE username = ?
                    """, (username,))
                    if cursor.rowcount > 0:
                        conn.commit()
                        return True, "حساب با موفقیت باز شد"
                    return False, "کاربر یافت نشد"
            return False, "سیستم احراز هویت در دسترس نیست"
        except Exception as e:
            self.logger.error(f"Error unlocking user: {e}")
            return False, f"خطا در باز کردن قفل کاربر: {str(e)}"
    
    def validate_password(self, password: str) -> Tuple[bool, str]:
        """Validate password strength"""
        try:
            if len(password) < 8:
                return False, "رمز عبور باید حداقل ۸ کاراکتر باشد"
            if not any(c.isupper() for c in password):
                return False, "رمز عبور باید شامل حداقل یک حرف بزرگ باشد"
            if not any(c.islower() for c in password):
                return False, "رمز عبور باید شامل حداقل یک حرف کوچک باشد"
            if not any(c.isdigit() for c in password):
                return False, "رمز عبور باید شامل حداقل یک عدد باشد"
            if not any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
                return False, "رمز عبور باید شامل حداقل یک کاراکتر خاص باشد"
            return True, "رمز عبور معتبر است"
        except Exception as e:
            self.logger.error(f"Error validating password: {e}")
            return False, "خطا در اعتبارسنجی رمز عبور"

# Global security manager instance
security_manager = SecurityManager()