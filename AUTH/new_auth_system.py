import sqlite3
import hashlib
import os
import json
from datetime import datetime, timedelta
from enum import Enum
import logging
from typing import Optional, Dict, List, Tuple

# تنظیمات لاگ‌گیری
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filename='auth_system.log'
)
logger = logging.getLogger(__name__)

class UserRole(Enum):
    ROOT = "root"
    ADMIN = "admin"
    GUEST = "guest"

class AuthSystem:
    def __init__(self, db_path: str = "db/auth_system.db"):
        self.db_path = db_path
        self._init_db()
    
    def _get_connection(self):
        """ایجاد اتصال به دیتابیس"""
        return sqlite3.connect(self.db_path)
    
    def _init_db(self):
        """مقداردهی اولیه جداول دیتابیس"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            
            # جدول کاربران
            cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                role TEXT NOT NULL,
                is_active BOOLEAN DEFAULT 1,
                last_login TIMESTAMP,
                login_attempts INTEGER DEFAULT 0,
                locked_until TIMESTAMP,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            ''')
            
            # ایجاد کاربر ریشه در صورت عدم وجود
            cursor.execute("SELECT * FROM users WHERE username = 'root'")
            if not cursor.fetchone():
                self._create_user('root', 'root123', UserRole.ROOT)
                logger.info("کاربر ریشه پیش‌فرض ایجاد شد")
            
            conn.commit()
    
    def _hash_password(self, password: str, salt: str = None) -> Tuple[str, str]:
        """هش کردن رمز عبور با استفاده از الگوریتم PBKDF2"""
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
        """ایجاد کاربر جدید"""
        logger.info(f"Attempting to create user: {username} with role: {role}")
        
        if not isinstance(role, UserRole):
            logger.error(f"Invalid role type: {type(role)}. Expected UserRole enum.")
            return False
            
        if role not in UserRole:
            error_msg = f"نقش کاربر نامعتبر است: {role}. نقش‌های معتبر: {[r.name for r in UserRole]}"
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        try:
            password_hash, salt = self._hash_password(password)
            logger.debug(f"Password hashed successfully for user: {username}")
            
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                # Check if user already exists
                cursor.execute('SELECT id FROM users WHERE username = ?', (username,))
                if cursor.fetchone():
                    logger.warning(f"User already exists: {username}")
                    return False
                
                # Create the user
                cursor.execute('''
                INSERT INTO users (username, password_hash, salt, role, is_active)
                VALUES (?, ?, ?, ?, 1)
                ''', (username, password_hash, salt, role.value))
                
                conn.commit()
                logger.info(f"User created successfully: {username}")
                return True
        except sqlite3.IntegrityError:
            logger.warning(f"نام کاربری '{username}' قبلاً استفاده شده است")
            return False
    
    def authenticate(self, username: str, password: str) -> Optional[Dict]:
        """احراز هویت کاربر"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
            SELECT id, username, password_hash, salt, role, is_active, 
                   login_attempts, locked_until 
            FROM users 
            WHERE username = ?
            ''', (username,))
            
            user = cursor.fetchone()
            
            if not user:
                logger.warning(f"تلاش ناموفق برای ورود با نام کاربری ناموجود: {username}")
                return None
                
            user_id, db_username, db_hash, salt, role, is_active, attempts, locked_until = user
            
            # بررسی قفل بودن حساب
            if locked_until and datetime.now() < datetime.fromisoformat(locked_until):
                logger.warning(f"حساب کاربری {username} قفل شده است")
                return None
                
            # بررسی غیرفعال بودن حساب
            if not is_active:
                logger.warning(f"حساب کاربری {username} غیرفعال است")
                return None
                
            # بررسی رمز عبور
            password_hash, _ = self._hash_password(password, salt)
            
            if password_hash == db_hash:
                # ورود موفق
                cursor.execute('''
                UPDATE users 
                SET last_login = ?, login_attempts = 0, locked_until = NULL 
                WHERE id = ?
                ''', (datetime.now(), user_id))
                conn.commit()
                
                logger.info(f"ورود موفق کاربر: {username}")
                return {
                    'id': user_id,
                    'username': db_username,
                    'role': UserRole(role),
                    'is_active': bool(is_active)
                }
            else:
                # ورود ناموفق
                attempts += 1
                max_attempts = 5
                lockout_minutes = 30
                
                if attempts >= max_attempts:
                    locked_until = datetime.now() + timedelta(minutes=lockout_minutes)
                    logger.warning(f"حساب کاربری {username} به دلیل تلاش‌های ناموفق قفل شد")
                else:
                    locked_until = None
                    
                cursor.execute('''
                UPDATE users 
                SET login_attempts = ?, locked_until = ? 
                WHERE id = ?
                ''', (attempts, locked_until.isoformat() if locked_until else None, user_id))
                conn.commit()
                
                logger.warning(f"ورود ناموفق برای کاربر: {username} (تلاش {attempts} از {max_attempts})")
                return None
    
    def create_user(self, current_user: Dict, username: str, password: str, role: UserRole) -> bool:
        """ایجاد کاربر جدید توسط کاربر ریشه"""
        logger.info(f"Attempting to create user {username} by {current_user.get('username', 'unknown')}")
        
        # Check if current user has root privileges
        if not isinstance(current_user, dict) or 'role' not in current_user:
            logger.error("Invalid current_user object")
            return False
            
        current_user_role = current_user.get('role')
        if hasattr(current_user_role, 'value'):  # If it's an enum
            current_user_role = current_user_role.value
            
        if current_user_role != 'root':
            logger.warning(f"User {current_user.get('username', 'unknown')} does not have permission to create users")
            return False
            
        # Validate role
        if not isinstance(role, UserRole):
            logger.error(f"Invalid role type: {type(role)}. Expected UserRole enum.")
            return False
            
        # Validate username and password
        if not username or not password:
            logger.error("Username and password are required")
            return False
            
        return self._create_user(username, password, role)
    
    def change_password(self, username: str, current_password: str, new_password: str) -> bool:
        """تغییر رمز عبور"""
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
            SELECT password_hash, salt FROM users WHERE username = ?
            ''', (username,))
            
            result = cursor.fetchone()
            if not result:
                return False
                
            db_hash, salt = result
            current_hash, _ = self._hash_password(current_password, salt)
            
            if current_hash == db_hash:
                new_hash, new_salt = self._hash_password(new_password)
                cursor.execute('''
                UPDATE users 
                SET password_hash = ?, salt = ?, login_attempts = 0, locked_until = NULL 
                WHERE username = ?
                ''', (new_hash, new_salt, username))
                conn.commit()
                logger.info(f"رمز عبور کاربر {username} با موفقیت تغییر یافت")
                return True
            return False
    
    def get_all_users(self, current_user: Dict) -> List[Dict]:
        """دریافت لیست تمام کاربران (فقط برای کاربر ریشه)"""
        if current_user['role'] != UserRole.ROOT:
            return []
            
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
            SELECT id, username, role, is_active, last_login 
            FROM users
            ''')
            
            users = []
            for user_id, username, role, is_active, last_login in cursor.fetchall():
                users.append({
                    'id': user_id,
                    'username': username,
                    'role': UserRole(role),
                    'is_active': bool(is_active),
                    'last_login': last_login
                })
            
            return users
    
    def delete_user(self, current_user: Dict, username: str) -> bool:
        """حذف کاربر (فقط برای کاربر ریشه)"""
        if current_user['role'] != UserRole.ROOT:
            logger.warning(f"کاربر {current_user['username']} مجوز حذف کاربر را ندارد")
            return False
            
        if username == current_user['username']:
            logger.warning("کاربر نمی‌تواند حساب خود را حذف کند")
            return False
            
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
            DELETE FROM users WHERE username = ?
            ''', (username,))
            
            if cursor.rowcount > 0:
                conn.commit()
                logger.info(f"کاربر {username} با موفقیت حذف شد")
                return True
            
            return False
    
    def toggle_user_status(self, current_user: Dict, username: str) -> bool:
        """تغییر وضعیت فعال/غیرفعال کاربر (فقط برای کاربر ریشه)"""
        if current_user['role'] != UserRole.ROOT:
            logger.warning(f"کاربر {current_user['username']} مجوز تغییر وضعیت کاربر را ندارد")
            return False
            
        if username == current_user['username']:
            logger.warning("کاربر نمی‌تواند وضعیت حساب خود را تغییر دهد")
            return False
            
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
            UPDATE users 
            SET is_active = NOT is_active,
                login_attempts = 0,
                locked_until = NULL
            WHERE username = ?
            ''', (username,))
            
            if cursor.rowcount > 0:
                conn.commit()
                cursor.execute('SELECT is_active FROM users WHERE username = ?', (username,))
                is_active = cursor.fetchone()[0]
                status = "فعال" if is_active else "غیرفعال"
                logger.info(f"وضعیت کاربر {username} به {status} تغییر یافت")
                return True
            
            return False
    
    def unlock_user(self, current_user: Dict, username: str) -> bool:
        """باز کردن قفل حساب کاربری (فقط برای کاربر ریشه)"""
        if current_user['role'] != UserRole.ROOT:
            logger.warning(f"کاربر {current_user['username']} مجوز باز کردن قفل حساب را ندارد")
            return False
            
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
            UPDATE users 
            SET login_attempts = 0,
                locked_until = NULL
            WHERE username = ?
            ''', (username,))
            
            if cursor.rowcount > 0:
                conn.commit()
                logger.info(f"قفل حساب کاربری {username} باز شد")
                return True
            
            return False
    
    def change_user_role(self, current_user: Dict, username: str, new_role: UserRole) -> bool:
        """تغییر نقش کاربر (فقط برای کاربر ریشه)"""
        if current_user['role'] != UserRole.ROOT:
            logger.warning(f"کاربر {current_user['username']} مجوز تغییر نقش کاربر را ندارد")
            return False
            
        if username == current_user['username']:
            logger.warning("کاربر نمی‌تواند نقش خود را تغییر دهد")
            return False
            
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
            UPDATE users 
            SET role = ?
            WHERE username = ?
            ''', (new_role.value, username))
            
            if cursor.rowcount > 0:
                conn.commit()
                logger.info(f"نقش کاربر {username} به {new_role.value} تغییر یافت")
                return True
            
            return False
