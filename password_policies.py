#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Password Policies - قوانین رمز عبور

Password validation and policy enforcement for the authentication system.
"""

import re
from typing import Tuple, List
from auth_models import PasswordPolicy

class PasswordValidator:
    """Password validation and policy enforcement"""
    
    def __init__(self, policy: PasswordPolicy = None):
        """Initialize with password policy"""
        self.policy = policy or PasswordPolicy()
    
    def validate_password(self, password: str) -> Tuple[bool, List[str]]:
        """
        Validate password against policy
        
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Check minimum length
        if len(password) < self.policy.min_length:
            errors.append(f"رمز عبور باید حداقل {self.policy.min_length} کاراکتر باشد")
        
        # Check uppercase requirement
        if self.policy.require_uppercase and not any(c.isupper() for c in password):
            errors.append("رمز عبور باید شامل حداقل یک حرف بزرگ باشد")
        
        # Check lowercase requirement
        if self.policy.require_lowercase and not any(c.islower() for c in password):
            errors.append("رمز عبور باید شامل حداقل یک حرف کوچک باشد")
        
        # Check digits requirement
        if self.policy.require_digits and not any(c.isdigit() for c in password):
            errors.append("رمز عبور باید شامل حداقل یک عدد باشد")
        
        # Check special characters requirement
        if self.policy.require_special_chars:
            special_chars = "!@#$%^&*()_+-=[]{}|;:,.<>?"
            if not any(c in special_chars for c in password):
                errors.append("رمز عبور باید شامل حداقل یک کاراکتر خاص باشد")
        
        # Check for common weak passwords
        weak_passwords = [
            "password", "123456", "qwerty", "admin", "root",
            "user", "guest", "test", "demo", "sample"
        ]
        if password.lower() in weak_passwords:
            errors.append("رمز عبور انتخابی بسیار ضعیف است")
        
        # Check for sequential characters
        if self._has_sequential_chars(password):
            errors.append("رمز عبور نباید شامل کاراکترهای متوالی باشد")
        
        return len(errors) == 0, errors
    
    def _has_sequential_chars(self, password: str) -> bool:
        """Check for sequential characters like 123 or abc"""
        for i in range(len(password) - 2):
            # Check for ascending sequence
            if (ord(password[i]) + 1 == ord(password[i+1]) and 
                ord(password[i+1]) + 1 == ord(password[i+2])):
                return True
            # Check for descending sequence
            if (ord(password[i]) - 1 == ord(password[i+1]) and 
                ord(password[i+1]) - 1 == ord(password[i+2])):
                return True
        return False
    
    def generate_password_strength_score(self, password: str) -> Tuple[int, str]:
        """
        Generate password strength score (0-100)
        
        Returns:
            Tuple of (score, description)
        """
        score = 0
        
        # Length bonus
        if len(password) >= 8:
            score += 20
        if len(password) >= 12:
            score += 10
        if len(password) >= 16:
            score += 10
        
        # Character variety bonus
        if any(c.isupper() for c in password):
            score += 15
        if any(c.islower() for c in password):
            score += 15
        if any(c.isdigit() for c in password):
            score += 15
        if any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
            score += 15
        
        # Determine strength description
        if score >= 80:
            description = "بسیار قوی"
        elif score >= 60:
            description = "قوی"
        elif score >= 40:
            description = "متوسط"
        elif score >= 20:
            description = "ضعیف"
        else:
            description = "بسیار ضعیف"
        
        return min(score, 100), description
    
    def suggest_password_improvements(self, password: str) -> List[str]:
        """Suggest improvements for password"""
        suggestions = []
        
        if len(password) < 8:
            suggestions.append("طول رمز عبور را افزایش دهید")
        
        if not any(c.isupper() for c in password):
            suggestions.append("حروف بزرگ اضافه کنید")
        
        if not any(c.islower() for c in password):
            suggestions.append("حروف کوچک اضافه کنید")
        
        if not any(c.isdigit() for c in password):
            suggestions.append("اعداد اضافه کنید")
        
        if not any(c in "!@#$%^&*()_+-=[]{}|;:,.<>?" for c in password):
            suggestions.append("کاراکترهای خاص اضافه کنید")
        
        return suggestions

# Default password validator instance
default_validator = PasswordValidator()
