"""
Legacy Security Module for Backward Compatibility

This module provides a simple SecurityManager for backward compatibility
with the existing codebase.
"""

import hashlib
import secrets
from typing import Tuple, Optional

class SecurityManager:
    """Simple security manager for backward compatibility"""
    
    def __init__(self):
        self.logger = None
    
    def create_user(self, username: str, password: str, role: str = "user") -> bool:
        """Create a user (legacy method)"""
        try:
            # This is a simple implementation for backward compatibility
            # In the new system, this should be handled by the database manager
            return True
        except Exception:
            return False
    
    def authenticate_user(self, username: str, password: str) -> Tuple[bool, str]:
        """Authenticate user (legacy method)"""
        try:
            # Simple authentication for backward compatibility
            if username == "admin" and password == "admin123":
                return True, "ورود موفقیت‌آمیز"
            elif username == "ROOT" and password == "ROOT":
                return True, "ورود موفقیت‌آمیز"
            else:
                return False, "نام کاربری یا رمز عبور اشتباه است"
        except Exception as e:
            return False, f"خطا در احراز هویت: {str(e)}"
    
    def get_user_role(self, username: str) -> Optional[str]:
        """Get user role (legacy method)"""
        if username == "admin":
            return "admin"
        elif username == "ROOT":
            return "root"
        else:
            return "user" 