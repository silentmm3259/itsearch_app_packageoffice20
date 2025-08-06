import os
import sys
from enum import Enum
import sqlite3
import hashlib

class UserRole(Enum):
    ROOT = "root"
    ADMIN = "admin"
    GUEST = "guest"

class AuthAdapter:
    def __init__(self, db_path: str = "db/auth_system.db"):
        self.db_path = db_path
        self._init_db()
        
    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
        
    def _init_db(self):
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                role TEXT NOT NULL,
                is_active BOOLEAN DEFAULT 1,
                failed_attempts INTEGER DEFAULT 0,
                last_failed_attempt TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP
            )''')
            conn.commit()
            
            # Create default root user if not exists
            cursor.execute('SELECT id FROM users WHERE username = ?', ('root',))
            if not cursor.fetchone():
                self._create_user('root', 'root123', UserRole.ROOT)
                
    def _hash_password(self, password: str, salt: str = None) -> tuple:
        if salt is None:
            salt = os.urandom(32).hex()
        password_hash = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            100000
        ).hex()
        return password_hash, salt
        
    def _create_user(self, username: str, password: str, role: UserRole) -> bool:
        password_hash, salt = self._hash_password(password)
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                INSERT INTO users (username, password_hash, salt, role)
                VALUES (?, ?, ?, ?)
                ''', (username, password_hash, salt, role.value))
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            return False
            
    def login(self, username: str, password: str) -> dict:
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
            SELECT * FROM users 
            WHERE username = ? AND is_active = 1
            ''', (username,))
            user = cursor.fetchone()
            
            if not user:
                return {'success': False, 'message': 'کاربر یافت نشد'}
                
            stored_hash = user['password_hash']
            salt = user['salt']
            input_hash, _ = self._hash_password(password, salt)
            
            if input_hash == stored_hash:
                # Update last login
                cursor.execute('''
                UPDATE users 
                SET last_login = CURRENT_TIMESTAMP,
                    failed_attempts = 0
                WHERE id = ?
                ''', (user['id'],))
                conn.commit()
                
                return {
                    'success': True,
                    'user_id': user['id'],
                    'username': user['username'],
                    'role': user['role'],
                    'is_admin': user['role'] in ['admin', 'root']
                }
            else:
                # Update failed login attempt
                cursor.execute('''
                UPDATE users 
                SET failed_attempts = failed_attempts + 1,
                    last_failed_attempt = CURRENT_TIMESTAMP
                WHERE id = ?
                ''', (user['id'],))
                conn.commit()
                return {'success': False, 'message': 'رمز عبور نامعتبر است'}
                
    def change_password(self, username: str, current_password: str, new_password: str) -> dict:
        # Verify current password
        login_result = self.login(username, current_password)
        if not login_result['success']:
            return {'success': False, 'message': 'رمز عبور فعلی نامعتبر است'}
            
        # Update to new password
        password_hash, salt = self._hash_password(new_password)
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
            UPDATE users 
            SET password_hash = ?, salt = ?
            WHERE username = ?
            ''', (password_hash, salt, username))
            conn.commit()
            
        return {'success': True, 'message': 'رمز عبور با موفقیت تغییر یافت'}
        
    def create_user(self, current_username: str, current_password: str, 
                   new_username: str, new_password: str, is_admin: bool = False) -> dict:
        # Verify admin privileges
        login_result = self.login(current_username, current_password)
        if not login_result['success']:
            return {'success': False, 'message': 'احراز هویت ناموفق'}
            
        if login_result['role'] not in ['admin', 'root']:
            return {'success': False, 'message': 'شما مجوز ایجاد کاربر را ندارید'}
            
        # Create new user
        role = UserRole.ADMIN if is_admin else UserRole.GUEST
        success = self._create_user(new_username, new_password, role)
        
        if success:
            return {'success': True, 'message': 'کاربر با موفقیت ایجاد شد'}
        else:
            return {'success': False, 'message': 'نام کاربری تکراری است'}
    
    def list_users(self, username: str, password: str) -> dict:
        # Verify admin privileges
        login_result = self.login(username, password)
        if not login_result['success']:
            return {'success': False, 'message': 'احراز هویت ناموفق'}
            
        if login_result['role'] not in ['admin', 'root']:
            return {'success': False, 'message': 'شما مجوز مشاهده لیست کاربران را ندارید'}
            
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
            SELECT id, username, role, is_active, last_login 
            FROM users
            ORDER BY id
            ''')
            users = cursor.fetchall()
            
            return {
                'success': True,
                'users': [dict(user) for user in users]
            }
