#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Authentication Exceptions - استثناهای احراز هویت

Custom exceptions for the authentication system.
"""

class AuthenticationError(Exception):
    """Base authentication error"""
    def __init__(self, message: str, error_code: str = None):
        self.message = message
        self.error_code = error_code
        super().__init__(self.message)

class AccountLockedError(AuthenticationError):
    """Account is locked due to too many failed attempts"""
    def __init__(self, username: str, locked_until: str = None):
        self.username = username
        self.locked_until = locked_until
        message = f"حساب کاربری {username} قفل شده است"
        if locked_until:
            message += f" تا {locked_until}"
        super().__init__(message, "ACCOUNT_LOCKED")

class InvalidCredentialsError(AuthenticationError):
    """Invalid username or password"""
    def __init__(self):
        super().__init__("نام کاربری یا رمز عبور اشتباه است", "INVALID_CREDENTIALS")

class AccountInactiveError(AuthenticationError):
    """Account is inactive"""
    def __init__(self, username: str):
        self.username = username
        super().__init__(f"حساب کاربری {username} غیرفعال است", "ACCOUNT_INACTIVE")

class PasswordValidationError(AuthenticationError):
    """Password does not meet requirements"""
    def __init__(self, message: str):
        super().__init__(message, "PASSWORD_VALIDATION_ERROR")

class UserNotFoundError(AuthenticationError):
    """User does not exist"""
    def __init__(self, username: str):
        self.username = username
        super().__init__(f"کاربر {username} یافت نشد", "USER_NOT_FOUND")

class UserAlreadyExistsError(AuthenticationError):
    """User already exists"""
    def __init__(self, username: str):
        self.username = username
        super().__init__(f"کاربر {username} قبلاً وجود دارد", "USER_ALREADY_EXISTS")

class DatabaseError(AuthenticationError):
    """Database operation error"""
    def __init__(self, message: str):
        super().__init__(f"خطا در پایگاه داده: {message}", "DATABASE_ERROR")

class SessionExpiredError(AuthenticationError):
    """Session has expired"""
    def __init__(self):
        super().__init__("نشست منقضی شده است", "SESSION_EXPIRED")

class InsufficientPermissionsError(AuthenticationError):
    """User does not have required permissions"""
    def __init__(self, required_role: str):
        self.required_role = required_role
        super().__init__(f"دسترسی کافی ندارید. نقش مورد نیاز: {required_role}", "INSUFFICIENT_PERMISSIONS")
