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
    filename='auth.log'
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
        self._ensure_tables()
    
    def _get_connection(self) -> sqlite3.Connection:
        """Get a database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def _ensure_tables(self) -> None:
        """Ensure required tables exist"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            # secure_users table should be created by consolidate_users.py
            # Just verify it exists
            cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name='secure_users'
            """)
            if not cursor.fetchone():
                raise RuntimeError("secure_users table does not exist. Run consolidate_users.py first.")
    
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
    
    def _verify_password(self, password: str, stored_hash: str, salt: bytes) -> bool:
        """Verify a password against a stored hash and salt"""
        key, _ = self._hash_password(password, salt)
        # Convert both to hex strings for comparison to avoid encoding issues
        return key.hex() == stored_hash
    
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
                locked_until = datetime.fromisoformat(locked_until)
                if datetime.now() < locked_until:
                    return True
                else:
                    # Lock has expired, reset failed attempts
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
    
    def _is_account_locked(self, user: Dict) -> Optional[datetime]:
        """Check if account is locked and return lock expiration"""
        if user.get('failed_attempts', 0) >= MAX_LOGIN_ATTEMPTS:
            if not user.get('locked_until'):
                return None
                
            locked_until = datetime.fromisoformat(user['locked_until'])
            if datetime.now() < locked_until:
                return locked_until
            
            # Lock has expired, reset failed attempts
            self._reset_failed_attempts(user['username'])
            return None
            
        return None
                SET failed_attempts = 0, locked_until = NULL 
                WHERE id = ?
                """, (user['id'],))
                conn.commit()
        
        return None
    
    def authenticate(self, username: str, password: str) -> Dict:
        """
        Authenticate a user
        
        Args:
            username: The username to authenticate
            password: The password to verify
            
        Returns:
            User data if authentication succeeds
            
        Raises:
            InvalidCredentials: If username or password is incorrect
            AccountLocked: If account is locked due to too many failed attempts
            AuthError: For other authentication errors
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                # Get user by username
                cursor.execute("""
                SELECT * FROM secure_users 
                WHERE username = ?
                """, (username,))
                
                user_row = cursor.fetchone()
                
                if not user_row:
                    logger.warning(f"Login failed: User '{username}' not found")
                    raise InvalidCredentials("Invalid username or password")
                
                user = dict(user_row)
                
                # Check if account is locked
                if locked_until := self._is_account_locked(user):
                    logger.warning(f"Login failed: Account for '{username}' is locked until {locked_until}")
                    raise AccountLocked(locked_until)
                
                # Verify password
                salt = user['salt']
                if isinstance(salt, str):
                    salt = salt.encode('latin1')
                
                if not self._verify_password(password, user['password_hash'], salt):
                    # Increment failed attempts
                    new_attempts = user.get('failed_attempts', 0) + 1
                    locked_until = None
                    
                    if new_attempts >= MAX_LOGIN_ATTEMPTS:
                        locked_until = (datetime.now() + timedelta(minutes=LOCKOUT_MINUTES)).isoformat()
                        logger.warning(f"Account for '{username}' locked until {locked_until}")
                    
                    cursor.execute("""
                    UPDATE secure_users 
                    SET failed_attempts = ?, locked_until = ?
                    WHERE id = ?
                    """, (new_attempts, locked_until, user['id']))
                    conn.commit()
                    
                    logger.warning(f"Login failed: Invalid password for user '{username}' (attempt {new_attempts})")
                    raise InvalidCredentials("Invalid username or password")
                
                # Reset failed attempts on successful login
                cursor.execute("""
                UPDATE secure_users 
                SET failed_attempts = 0, locked_until = NULL, last_login = ?
                WHERE id = ?
                """, (datetime.now().isoformat(), user['id']))
                conn.commit()
                
                logger.info(f"User '{username}' logged in successfully")
                return dict(user)
                
        except sqlite3.Error as e:
            logger.error(f"Database error during authentication: {e}")
            raise AuthError("Authentication service unavailable") from e
        except Exception as e:
            if not isinstance(e, (InvalidCredentials, AccountLocked)):
                logger.error(f"Unexpected error during authentication: {e}")
                raise AuthError("Authentication failed") from e
            raise
    
    def create_user(self, username: str, password: str, **user_data) -> Dict:
        """
        Create a new user
        
        Args:
            username: The username
            password: The password
            **user_data: Additional user data (email, full_name, etc.)
            
        Returns:
            The created user data
            
        Raises:
            AuthError: If user creation fails
        """
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                # Check if user exists
                cursor.execute("SELECT id FROM secure_users WHERE username = ?", (username,))
                if cursor.fetchone():
                    raise AuthError(f"Username '{username}' already exists")
                
                # Hash password
                password_hash, salt = self._hash_password(password)
                
                # Insert new user
                cursor.execute("""
                INSERT INTO secure_users 
                (username, password_hash, salt, role, is_active, created_at, password_changed)
                VALUES (?, ?, ?, ?, 1, ?, 1)
                """, (
                    username,
                    password_hash.decode('latin1'),
                    salt,
                    user_data.get('role', 'user'),
                    datetime.now().isoformat()
                ))
                
                user_id = cursor.lastrowid
                
                # Update any additional user data
                if user_data:
                    set_clause = ", ".join(f"{k} = ?" for k in user_data.keys())
                    values = list(user_data.values())
                    values.append(user_id)
                    
                    cursor.execute(f"""
                    UPDATE secure_users 
                    SET {set_clause}
                    WHERE id = ?
                    """, values)
                
                conn.commit()
                
                # Get the created user
                cursor.execute("SELECT * FROM secure_users WHERE id = ?", (user_id,))
                user = dict(cursor.fetchone())
                
                logger.info(f"Created new user: {username}")
                return user
                
        except sqlite3.Error as e:
            logger.error(f"Database error creating user: {e}")
            raise AuthError("Failed to create user") from e
        except Exception as e:
            if not isinstance(e, AuthError):
                logger.error(f"Unexpected error creating user: {e}")
                raise AuthError("Failed to create user") from e
            raise

# Global instance
auth_system = AuthSystem()
