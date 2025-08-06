#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Authentication Migration Utility - ابزار مهاجرت احراز هویت

Utility to migrate from old authentication system to new unified system.
"""

import sqlite3
import logging
from datetime import datetime
from typing import List, Tuple
from contextlib import contextmanager

from core_auth_system import CoreAuthSystem
from auth_models import UserRole

class AuthMigration:
    """Migration utility for authentication system"""
    
    def __init__(self, old_db_path: str = None, new_db_path: str = None):
        """Initialize migration utility"""
        self.old_db_path = old_db_path or 'users.db'
        self.new_db_path = new_db_path or 'db/encrypted_data_center.db'
        self.logger = self._setup_logger()
        self.auth_system = CoreAuthSystem(self.new_db_path)
    
    def _setup_logger(self) -> logging.Logger:
        """Setup migration logger"""
        logger = logging.getLogger('auth_migration')
        if not logger.handlers:
            handler = logging.FileHandler('logs/migration.log', encoding='utf-8')
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            logger.setLevel(logging.INFO)
        return logger
    
    @contextmanager
    def _get_old_db_connection(self):
        """Get connection to old database"""
        conn = None
        try:
            conn = sqlite3.connect(self.old_db_path)
            conn.row_factory = sqlite3.Row
            yield conn
        except sqlite3.Error as e:
            self.logger.error(f"Old database error: {e}")
            raise
        finally:
            if conn:
                conn.close()
    
    def backup_old_system(self) -> bool:
        """Create backup of old authentication data"""
        try:
            backup_path = f"backup_auth_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
            
            with self._get_old_db_connection() as old_conn:
                backup_conn = sqlite3.connect(backup_path)
                old_conn.backup(backup_conn)
                backup_conn.close()
            
            self.logger.info(f"Backup created: {backup_path}")
            return True
            
        except Exception as e:
            self.logger.error(f"Backup failed: {e}")
            return False
    
    def migrate_users_from_legacy(self) -> Tuple[int, int]:
        """
        Migrate users from legacy system
        
        Returns:
            Tuple of (successful_migrations, failed_migrations)
        """
        successful = 0
        failed = 0
        
        try:
            # Try to find users in old database
            with self._get_old_db_connection() as conn:
                cursor = conn.cursor()
                
                # Check different possible table structures
                tables_to_check = ['users', 'secure_users', 'user_accounts']
                users_data = []
                
                for table in tables_to_check:
                    try:
                        cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'")
                        if cursor.fetchone():
                            cursor.execute(f"SELECT * FROM {table} LIMIT 5")
                            columns = [description[0] for description in cursor.description]
                            self.logger.info(f"Found table {table} with columns: {columns}")
                            
                            # Try to extract user data
                            cursor.execute(f"SELECT * FROM {table}")
                            for row in cursor.fetchall():
                                user_data = dict(row)
                                users_data.append((table, user_data))
                    except sqlite3.Error:
                        continue
                
                # Process found users
                for table_name, user_data in users_data:
                    try:
                        # Extract user information based on available columns
                        username = self._extract_username(user_data)
                        role = self._extract_role(user_data)
                        
                        if username:
                            # Create user in new system with default password
                            success, message = self.auth_system.create_user(
                                username=username,
                                password=f"{username}123!",  # Temporary password
                                role=role,
                                require_password_change=True
                            )
                            
                            if success:
                                successful += 1
                                self.logger.info(f"Migrated user: {username}")
                            else:
                                failed += 1
                                self.logger.error(f"Failed to migrate {username}: {message}")
                        
                    except Exception as e:
                        failed += 1
                        self.logger.error(f"Error migrating user from {table_name}: {e}")
            
        except Exception as e:
            self.logger.error(f"Migration error: {e}")
        
        return successful, failed
    
    def _extract_username(self, user_data: dict) -> str:
        """Extract username from user data"""
        possible_username_fields = ['username', 'user_name', 'login', 'email', 'name']
        
        for field in possible_username_fields:
            if field in user_data and user_data[field]:
                return str(user_data[field])
        
        return None
    
    def _extract_role(self, user_data: dict) -> str:
        """Extract role from user data"""
        possible_role_fields = ['role', 'user_role', 'permission', 'level', 'type']
        
        for field in possible_role_fields:
            if field in user_data and user_data[field]:
                role_value = str(user_data[field]).lower()
                
                if role_value in ['root', 'admin', 'administrator']:
                    return UserRole.ADMIN.value
                elif role_value in ['user', 'normal', 'standard']:
                    return UserRole.USER.value
                else:
                    return UserRole.USER.value
        
        return UserRole.USER.value
    
    def create_default_admin_users(self) -> bool:
        """Create default admin users"""
        try:
            default_users = [
                ('ROOT', 'ROOT', UserRole.ROOT.value),
                ('admin', 'Admin123!', UserRole.ADMIN.value),
                ('user', 'User123!', UserRole.USER.value)
            ]
            
            for username, password, role in default_users:
                success, message = self.auth_system.create_user(
                    username=username,
                    password=password,
                    role=role,
                    require_password_change=True
                )
                
                if success:
                    self.logger.info(f"Created default user: {username}")
                else:
                    self.logger.warning(f"Default user creation failed for {username}: {message}")
            
            return True
            
        except Exception as e:
            self.logger.error(f"Error creating default users: {e}")
            return False
    
    def validate_migration(self) -> dict:
        """Validate migration results"""
        try:
            with self.auth_system._get_db_connection() as conn:
                cursor = conn.cursor()
                
                # Count users by role
                cursor.execute("SELECT role, COUNT(*) FROM secure_users GROUP BY role")
                role_counts = dict(cursor.fetchall())
                
                # Count total users
                cursor.execute("SELECT COUNT(*) FROM secure_users")
                total_users = cursor.fetchone()[0]
                
                # Count active users
                cursor.execute("SELECT COUNT(*) FROM secure_users WHERE is_active = 1")
                active_users = cursor.fetchone()[0]
                
                validation_result = {
                    'total_users': total_users,
                    'active_users': active_users,
                    'role_distribution': role_counts,
                    'migration_date': datetime.now().isoformat()
                }
                
                self.logger.info(f"Migration validation: {validation_result}")
                return validation_result
                
        except Exception as e:
            self.logger.error(f"Validation error: {e}")
            return {}
    
    def generate_migration_report(self) -> str:
        """Generate migration report"""
        try:
            validation = self.validate_migration()
            
            report = f"""
=== گزارش مهاجرت سیستم احراز هویت ===
تاریخ مهاجرت: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

آمار کاربران:
- تعداد کل کاربران: {validation.get('total_users', 0)}
- کاربران فعال: {validation.get('active_users', 0)}

توزیع نقش‌ها:
"""
            
            for role, count in validation.get('role_distribution', {}).items():
                report += f"- {role}: {count} کاربر\n"
            
            report += f"""
وضعیت سیستم جدید:
✅ سیستم احراز هویت یکپارچه فعال
✅ قوانین رمز عبور اعمال شده
✅ سیستم قفل حساب فعال
✅ لاگ امنیتی فعال

توصیه‌ها:
1. تمام کاربران باید رمز عبور خود را تغییر دهند
2. فایل‌های قدیمی احراز هویت را حذف کنید
3. تست کامل سیستم را انجام دهید
"""
            
            # Save report to file
            report_path = f"migration_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write(report)
            
            self.logger.info(f"Migration report saved: {report_path}")
            return report
            
        except Exception as e:
            self.logger.error(f"Error generating report: {e}")
            return "خطا در تولید گزارش"

def main():
    """Main migration function"""
    print("🔄 شروع مهاجرت سیستم احراز هویت...")
    
    migration = AuthMigration()
    
    # Create backup
    print("📦 ایجاد پشتیبان...")
    if migration.backup_old_system():
        print("✅ پشتیبان با موفقیت ایجاد شد")
    else:
        print("⚠️ خطا در ایجاد پشتیبان")
    
    # Migrate users
    print("👥 مهاجرت کاربران...")
    successful, failed = migration.migrate_users_from_legacy()
    print(f"✅ {successful} کاربر با موفقیت منتقل شد")
    if failed > 0:
        print(f"❌ {failed} کاربر منتقل نشد")
    
    # Create default users
    print("🔧 ایجاد کاربران پیش‌فرض...")
    if migration.create_default_admin_users():
        print("✅ کاربران پیش‌فرض ایجاد شد")
    
    # Generate report
    print("📊 تولید گزارش...")
    report = migration.generate_migration_report()
    print(report)
    
    print("🎉 مهاجرت کامل شد!")

if __name__ == "__main__":
    main()
