#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Session Manager - مدیریت نشست‌ها

Session management for the authentication system.
"""

import sqlite3
import secrets
import jwt
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from contextlib import contextmanager

from auth_models import User
from auth_exceptions import SessionExpiredError, DatabaseError

class SessionManager:
    """Session management for authenticated users"""
    
    def __init__(self, db_path: str, secret_key: str = None):
        """Initialize session manager"""
        self.db_path = db_path
        self.secret_key = secret_key or secrets.token_urlsafe(32)
        self.session_timeout_hours = 8
        self._initialize_session_table()
    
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
            raise DatabaseError(f"Database error: {e}")
        finally:
            if conn:
                conn.close()
    
    def _initialize_session_table(self):
        """Initialize session table"""
        with self._get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS user_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    session_token TEXT UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP NOT NULL,
                    ip_address TEXT,
                    user_agent TEXT,
                    is_active INTEGER DEFAULT 1,
                    FOREIGN KEY (user_id) REFERENCES secure_users (id)
                )
            """)
            conn.commit()
    
    def create_session(self, user: User, ip_address: str = None, 
                      user_agent: str = None) -> str:
        """Create a new session for user"""
        try:
            # Generate session token
            session_token = secrets.token_urlsafe(32)
            expires_at = datetime.now() + timedelta(hours=self.session_timeout_hours)
            
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO user_sessions 
                    (user_id, session_token, expires_at, ip_address, user_agent)
                    VALUES (?, ?, ?, ?, ?)
                """, (user.id, session_token, expires_at.isoformat(), 
                     ip_address, user_agent))
                conn.commit()
            
            return session_token
            
        except Exception as e:
            raise DatabaseError(f"Error creating session: {e}")
    
    def validate_session(self, session_token: str) -> Optional[int]:
        """Validate session token and return user_id"""
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT user_id, expires_at, is_active
                    FROM user_sessions 
                    WHERE session_token = ?
                """, (session_token,))
                
                result = cursor.fetchone()
                if not result:
                    return None
                
                user_id, expires_at, is_active = result
                
                # Check if session is active
                if not is_active:
                    return None
                
                # Check if session has expired
                expiry_time = datetime.fromisoformat(expires_at)
                if datetime.now() > expiry_time:
                    # Deactivate expired session
                    cursor.execute("""
                        UPDATE user_sessions 
                        SET is_active = 0 
                        WHERE session_token = ?
                    """, (session_token,))
                    conn.commit()
                    return None
                
                return user_id
                
        except Exception as e:
            raise DatabaseError(f"Error validating session: {e}")
    
    def refresh_session(self, session_token: str) -> bool:
        """Refresh session expiry time"""
        try:
            new_expires_at = datetime.now() + timedelta(hours=self.session_timeout_hours)
            
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE user_sessions 
                    SET expires_at = ?
                    WHERE session_token = ? AND is_active = 1
                """, (new_expires_at.isoformat(), session_token))
                
                conn.commit()
                return cursor.rowcount > 0
                
        except Exception as e:
            raise DatabaseError(f"Error refreshing session: {e}")
    
    def destroy_session(self, session_token: str) -> bool:
        """Destroy a session"""
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE user_sessions 
                    SET is_active = 0 
                    WHERE session_token = ?
                """, (session_token,))
                
                conn.commit()
                return cursor.rowcount > 0
                
        except Exception as e:
            raise DatabaseError(f"Error destroying session: {e}")
    
    def destroy_all_user_sessions(self, user_id: int) -> int:
        """Destroy all sessions for a user"""
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE user_sessions 
                    SET is_active = 0 
                    WHERE user_id = ?
                """, (user_id,))
                
                conn.commit()
                return cursor.rowcount
                
        except Exception as e:
            raise DatabaseError(f"Error destroying user sessions: {e}")
    
    def cleanup_expired_sessions(self) -> int:
        """Clean up expired sessions"""
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE user_sessions 
                    SET is_active = 0 
                    WHERE expires_at < ? AND is_active = 1
                """, (datetime.now().isoformat(),))
                
                conn.commit()
                return cursor.rowcount
                
        except Exception as e:
            raise DatabaseError(f"Error cleaning up sessions: {e}")
    
    def get_active_sessions(self, user_id: int) -> list:
        """Get active sessions for a user"""
        try:
            with self._get_db_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT session_token, created_at, expires_at, ip_address, user_agent
                    FROM user_sessions 
                    WHERE user_id = ? AND is_active = 1 AND expires_at > ?
                    ORDER BY created_at DESC
                """, (user_id, datetime.now().isoformat()))
                
                return [dict(row) for row in cursor.fetchall()]
                
        except Exception as e:
            raise DatabaseError(f"Error getting active sessions: {e}")

# JWT Token Manager for web applications
class JWTTokenManager:
    """JWT token management for web authentication"""
    
    def __init__(self, secret_key: str, token_expiry_hours: int = 8):
        """Initialize JWT token manager"""
        self.secret_key = secret_key
        self.token_expiry_hours = token_expiry_hours
        self.algorithm = 'HS256'
    
    def create_token(self, user: User) -> str:
        """Create JWT token for user"""
        payload = {
            'user_id': user.id,
            'username': user.username,
            'role': user.role.value,
            'exp': datetime.utcnow() + timedelta(hours=self.token_expiry_hours),
            'iat': datetime.utcnow()
        }
        
        return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
    
    def validate_token(self, token: str) -> Optional[Dict[str, Any]]:
        """Validate JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            raise SessionExpiredError()
        except jwt.InvalidTokenError:
            return None
    
    def refresh_token(self, token: str) -> Optional[str]:
        """Refresh JWT token"""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            # Create new token with extended expiry
            payload['exp'] = datetime.utcnow() + timedelta(hours=self.token_expiry_hours)
            payload['iat'] = datetime.utcnow()
            
            return jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        except jwt.InvalidTokenError:
            return None
