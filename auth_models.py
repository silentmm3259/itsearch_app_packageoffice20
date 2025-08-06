#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Authentication Models - مدل‌های احراز هویت

Data models and enums for the authentication system.
"""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional

class UserRole(Enum):
    """User roles enumeration"""
    ROOT = "root"
    ADMIN = "admin"
    USER = "user"
    GUEST = "guest"

class LoginResult(Enum):
    """Login attempt results"""
    SUCCESS = "success"
    INVALID_CREDENTIALS = "invalid_credentials"
    ACCOUNT_LOCKED = "account_locked"
    ACCOUNT_INACTIVE = "account_inactive"
    PASSWORD_EXPIRED = "password_expired"
    USER_NOT_FOUND = "user_not_found"

@dataclass
class User:
    """User data model"""
    id: int
    username: str
    role: UserRole
    is_active: bool
    password_changed: bool
    created_at: datetime
    last_login: Optional[datetime] = None
    failed_attempts: int = 0
    locked_until: Optional[datetime] = None

@dataclass
class LoginAttempt:
    """Login attempt data model"""
    id: Optional[int]
    username: str
    success: bool
    attempt_time: datetime
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    failure_reason: Optional[str] = None

@dataclass
class SecurityLog:
    """Security log entry model"""
    id: Optional[int]
    user_id: Optional[int]
    action: str
    details: Optional[str]
    ip_address: Optional[str]
    timestamp: datetime

@dataclass
class PasswordPolicy:
    """Password policy configuration"""
    min_length: int = 8
    require_uppercase: bool = True
    require_lowercase: bool = True
    require_digits: bool = True
    require_special_chars: bool = False
    max_login_attempts: int = 5
    lockout_duration_minutes: int = 30
