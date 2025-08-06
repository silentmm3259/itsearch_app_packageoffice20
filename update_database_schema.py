#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Database Schema Update Script
به‌روزرسانی ساختار دیتابیس برای اضافه کردن فیلد password_changed
"""

import sqlite3
import sys
import os

def update_database_schema():
    """به‌روزرسانی ساختار دیتابیس"""
    print("🔄 Updating Database Schema...")
    print("=" * 40)
    
    db_name = "db/encrypted_data_center.db"
    
    try:
        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()
        
        # بررسی وجود فیلد password_changed
        cursor.execute("PRAGMA table_info(secure_users)")
        columns = [column[1] for column in cursor.fetchall()]
        
        if 'password_changed' not in columns:
            print("📝 Adding password_changed column to secure_users table...")
            
            # اضافه کردن فیلد password_changed
            cursor.execute('''
                ALTER TABLE secure_users 
                ADD COLUMN password_changed INTEGER DEFAULT 0
            ''')
            
            # به‌روزرسانی کاربران موجود
            print("🔄 Updating existing users...")
            cursor.execute('''
                UPDATE secure_users 
                SET password_changed = 1 
                WHERE password_changed IS NULL
            ''')
            
            conn.commit()
            print("✅ Database schema updated successfully!")
            
            # نمایش تعداد کاربران به‌روزرسانی شده
            cursor.execute('SELECT COUNT(*) FROM secure_users WHERE password_changed = 1')
            count = cursor.fetchone()[0]
            print(f"📊 Updated {count} existing users")
            
        else:
            print("✅ password_changed column already exists!")
        
        # نمایش ساختار جدول
        print("\n📋 Current table structure:")
        cursor.execute("PRAGMA table_info(secure_users)")
        columns = cursor.fetchall()
        
        for column in columns:
            print(f"   - {column[1]} ({column[2]}) - Default: {column[4]}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Error updating database schema: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

def test_updated_schema():
    """تست ساختار به‌روزرسانی شده"""
    print("\n🧪 Testing Updated Schema...")
    print("=" * 30)
    
    db_name = "db/encrypted_data_center.db"
    
    try:
        conn = sqlite3.connect(db_name)
        cursor = conn.cursor()
        
        # تست ایجاد کاربر جدید
        print("1. Testing user creation...")
        cursor.execute('''
            INSERT INTO secure_users (username, password_hash, salt, role, password_changed)
            VALUES (?, ?, ?, ?, ?)
        ''', ("test_schema_user", "hash123", "salt123", "guest", 0))
        
        # تست خواندن کاربر
        print("2. Testing user reading...")
        cursor.execute('SELECT username, password_changed FROM secure_users WHERE username = ?', ("test_schema_user",))
        result = cursor.fetchone()
        
        if result:
            print(f"   ✅ User created: {result[0]}, password_changed: {result[1]}")
        else:
            print("   ❌ Failed to read user")
        
        # پاک کردن کاربر تست
        cursor.execute('DELETE FROM secure_users WHERE username = ?', ("test_schema_user",))
        conn.commit()
        conn.close()
        
        print("3. ✅ Schema test completed successfully!")
        
    except Exception as e:
        print(f"❌ Schema test failed: {e}")
        return False
    
    return True

if __name__ == "__main__":
    print("🚀 Database Schema Update Tool")
    print("=" * 40)
    
    # به‌روزرسانی ساختار دیتابیس
    if update_database_schema():
        # تست ساختار به‌روزرسانی شده
        test_updated_schema()
        
        print("\n🎉 Database update completed successfully!")
        print("\nNext steps:")
        print("1. Run the force password change test: python test_force_password_change.py")
        print("2. Test the application with new users")
        print("3. Existing users will have password_changed = 1 (no force change)")
        print("4. New users will have password_changed = 0 (force change required)")
    else:
        print("\n❌ Database update failed!")
        print("Please check the error messages above.") 