"""
Authentication Module

This module provides secure authentication using the consolidated secure_users table.
"""

import sqlite3
import hashlib
import secrets
import logging
from datetime import datetime, timedelta
from typing import Optional, Tuple, Dict, Any

# Configuration
DB_PATH = 'db/encrypted_data_center.db'
SALT_LENGTH = 32
HASH_ITERATIONS = 100000
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_MINUTES = 30

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename='logs/auth.log'
)
logger = logging.getLogger('auth')

class AuthError(Exception):
    """Base authentication error"""
    pass

class InvalidCredentials(AuthError):
    """Invalid username or password"""
    pass

class AccountLocked(AuthError):
    """Account is locked due to too many failed attempts"""
    def __init__(self, locked_until: datetime):
        self.locked_until = locked_until
        super().__init__(f"Account locked until {locked_until}")

class AuthSystem:
    """Authentication system using secure_users table"""
    
    def __init__(self, db_path: str = DB_PATH):
        """Initialize the authentication system"""
        self.db_path = db_path
        self._initialize_database()
    
    def _get_connection(self) -> sqlite3.Connection:
        """Get a database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def _initialize_database(self) -> None:
        """Ensure required tables exist and initialize admin user"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS secure_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                role TEXT DEFAULT 'user',
                is_active INTEGER DEFAULT 1,
                failed_attempts INTEGER DEFAULT 0,
                locked_until TIMESTAMP,
                last_login TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """)
            # Check if admin exists, create if not
            cursor.execute("SELECT username FROM secure_users WHERE username = 'admin'")
            if not cursor.fetchone():
                password = "Admin@123"
                key, salt = self._hash_password(password)
                cursor.execute("""
                    INSERT INTO secure_users (username, password_hash, salt, role)
                    VALUES (?, ?, ?, 'admin')
                """, ("admin", key.hex(), salt.hex()))
            conn.commit()
    
    def _hash_password(self, password: str, salt: Optional[bytes] = None) -> Tuple[bytes, bytes]:
        """Hash a password with a salt"""
        if salt is None:
            salt = secrets.token_bytes(SALT_LENGTH)
        key = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt,
            HASH_ITERATIONS
        )
        return key, salt
    
    def _verify_password(self, password: str, stored_hash: str, salt: str) -> bool:
        """Verify a password against a stored hash and salt"""
        try:
            salt_bytes = bytes.fromhex(salt)
            key, _ = self._hash_password(password, salt_bytes)
            return key.hex() == stored_hash
        except (ValueError, TypeError):
            return False
    
    def is_account_locked(self, username: str) -> bool:
        """Check if the specified user's account is currently locked"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT failed_attempts, locked_until 
                FROM secure_users 
                WHERE username = ?
            """, (username,))
            result = cursor.fetchone()
            if not result:
                return False
            failed_attempts = result['failed_attempts']
            locked_until = result['locked_until']
            if failed_attempts >= MAX_LOGIN_ATTEMPTS and locked_until:
                try:
                    locked_until_dt = datetime.fromisoformat(locked_until)
                    if datetime.now() < locked_until_dt:
                        return True
                    self._reset_failed_attempts(username)
                except (ValueError, TypeError):
                    self._reset_failed_attempts(username)
        return False
    
    def _reset_failed_attempts(self, username: str) -> None:
        """Reset failed login attempts for a user"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE secure_users 
                SET failed_attempts = 0, 
                    locked_until = NULL
                WHERE username = ?
            """, (username,))
            conn.commit()
    
    def _increment_failed_attempts(self, username: str) -> None:
        """Increment failed login attempts and lock account if needed"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT failed_attempts FROM secure_users 
                WHERE username = ?
            """, (username,))
            result = cursor.fetchone()
            if not result:
                return
            failed_attempts = result['failed_attempts'] + 1
            if failed_attempts >= MAX_LOGIN_ATTEMPTS:
                locked_until = datetime.now() + timedelta(minutes=LOCKOUT_MINUTES)
                cursor.execute("""
                    UPDATE secure_users 
                    SET failed_attempts = ?, 
                        locked_until = ?
                    WHERE username = ?
                """, (failed_attempts, locked_until.isoformat(), username))
            else:
                cursor.execute("""
                    UPDATE secure_users 
                    SET failed_attempts = ?
                    WHERE username = ?
                """, (failed_attempts, username))
            conn.commit()
    
    def authenticate(self, username: str, password: str) -> Dict[str, Any]:
        """
        Authenticate a user with username and password
        """
        if not username or not password:
            raise InvalidCredentials("Username and password are required")
        if self.is_account_locked(username):
            cursor = self._get_connection().cursor()
            cursor.execute("""
                SELECT locked_until FROM secure_users 
                WHERE username = ?
            """, (username,))
            result = cursor.fetchone()
            locked_until = datetime.fromisoformat(result['locked_until']) if result and result['locked_until'] else None
            if locked_until:
                raise AccountLocked(locked_until)
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM secure_users 
                WHERE username = ?
            """, (username,))
            user = cursor.fetchone()
            if not user:
                raise InvalidCredentials("Invalid username or password")
            if not self._verify_password(password, user['password_hash'], user['salt']):
                self._increment_failed_attempts(username)
                raise InvalidCredentials("Invalid username or password")
            if user['failed_attempts'] > 0:
                self._reset_failed_attempts(username)
            cursor.execute("""
                UPDATE secure_users 
                SET last_login = ?
                WHERE id = ?
            """, (datetime.now().isoformat(), user['id']))
            conn.commit()
            return dict(user)

# Global instance
auth_system = AuthSystem()