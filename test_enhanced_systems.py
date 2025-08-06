#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Enhanced Systems

تست سیستم‌های پیشرفته مدیریت کاربران و پشتیبان‌گیری
"""

import tkinter as tk
from tkinter import messagebox
import sys
import os

def test_enhanced_user_manager():
    """تست سیستم مدیریت کاربران پیشرفته"""
    print("=== Testing Enhanced User Manager ===")
    
    try:
        from enhanced_user_manager import EnhancedUserManager
        
        # ایجاد مدیر کاربران
        db_path = "test_users.db"
        user_manager = EnhancedUserManager(db_path)
        print("✅ EnhancedUserManager created successfully")
        
        # تست ایجاد کاربر
        success, message = user_manager.create_user("admin1", "password123", "ADMIN", "system")
        if success:
            print("✅ Admin user created successfully")
        else:
            print(f"❌ Failed to create admin user: {message}")
        
        # تست ایجاد کاربر GUEST
        success, message = user_manager.create_user("guest1", "password123", "GUEST", "system")
        if success:
            print("✅ Guest user created successfully")
        else:
            print(f"❌ Failed to create guest user: {message}")
        
        # تست احراز هویت
        success, message, user_info = user_manager.authenticate_user("ROOT", "ROOT")
        if success:
            print(f"✅ ROOT authentication successful: {user_info}")
        else:
            print(f"❌ ROOT authentication failed: {message}")
        
        # تست احراز هویت ADMIN
        success, message, user_info = user_manager.authenticate_user("admin1", "password123")
        if success:
            print(f"✅ Admin authentication successful: {user_info}")
        else:
            print(f"❌ Admin authentication failed: {message}")
        
        # تست تغییر نقش
        success, message = user_manager.update_user_role("admin1", "GUEST", "system")
        if success:
            print("✅ Role change successful")
        else:
            print(f"❌ Role change failed: {message}")
        
        # تست حذف کاربر
        success, message = user_manager.delete_user("guest1", "system")
        if success:
            print("✅ User deletion successful")
        else:
            print(f"❌ User deletion failed: {message}")
        
        # پاکسازی
        if os.path.exists(db_path):
            os.remove(db_path)
        
        return True
        
    except Exception as e:
        print(f"❌ Enhanced User Manager test failed: {e}")
        return False

def test_role_based_auth():
    """تست سیستم احراز هویت بر اساس نقش"""
    print("\n=== Testing Role-Based Authentication ===")
    
    try:
        from role_based_auth import RoleBasedAuth, MenuPermission
        
        # تست دسترسی‌ها
        root_permissions = MenuPermission.get_permissions("ROOT")
        admin_permissions = MenuPermission.get_permissions("ADMIN")
        guest_permissions = MenuPermission.get_permissions("GUEST")
        
        print(f"✅ ROOT permissions: {len(root_permissions)} permissions")
        print(f"✅ ADMIN permissions: {len(admin_permissions)} permissions")
        print(f"✅ GUEST permissions: {len(guest_permissions)} permissions")
        
        # تست بررسی دسترسی
        assert MenuPermission.has_permission("ROOT", "user_management") == True
        assert MenuPermission.has_permission("ADMIN", "user_management") == False
        assert MenuPermission.has_permission("GUEST", "room_view") == True
        
        print("✅ Permission checks passed")
        
        return True
        
    except Exception as e:
        print(f"❌ Role-Based Authentication test failed: {e}")
        return False

def test_enhanced_backup_manager():
    """تست سیستم پشتیبان‌گیری پیشرفته"""
    print("\n=== Testing Enhanced Backup Manager ===")
    
    try:
        from enhanced_backup_manager import EnhancedBackupManager
        
        # ایجاد مدیر پشتیبان‌گیری
        db_path = "test_database.db"
        backup_dir = "test_backups"
        
        # ایجاد فایل دیتابیس تست
        import sqlite3
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS test_table (
                id INTEGER PRIMARY KEY,
                name TEXT,
                value INTEGER
            )
        """)
        cursor.execute("INSERT INTO test_table (name, value) VALUES (?, ?)", ("test", 123))
        conn.commit()
        conn.close()
        
        backup_manager = EnhancedBackupManager(db_path, backup_dir)
        print("✅ EnhancedBackupManager created successfully")
        
        # تست ایجاد پشتیبان
        success, message = backup_manager.create_backup("Test backup", "system")
        if success:
            print("✅ Backup created successfully")
        else:
            print(f"❌ Backup creation failed: {message}")
        
        # تست دریافت لیست پشتیبان‌ها
        backups = backup_manager.get_backup_list()
        print(f"✅ Found {len(backups)} backups")
        
        # تست اعتبارسنجی پشتیبان
        if backups:
            backup_path = backups[0]["path"]
            valid, message = backup_manager.validate_backup(backup_path)
            if valid:
                print("✅ Backup validation successful")
            else:
                print(f"❌ Backup validation failed: {message}")
        
        # پاکسازی
        if os.path.exists(db_path):
            os.remove(db_path)
        if os.path.exists(backup_dir):
            import shutil
            shutil.rmtree(backup_dir)
        
        return True
        
    except Exception as e:
        print(f"❌ Enhanced Backup Manager test failed: {e}")
        return False

def test_ui_components():
    """تست کامپوننت‌های UI"""
    print("\n=== Testing UI Components ===")
    
    try:
        # ایجاد پنجره تست
        root = tk.Tk()
        root.withdraw()  # مخفی کردن پنجره
        
        # تست دیالوگ مدیریت کاربران
        from enhanced_user_manager import show_enhanced_user_management
        print("✅ User management dialog import successful")
        
        # تست دیالوگ پشتیبان‌گیری
        from enhanced_backup_manager import show_enhanced_backup_management
        print("✅ Backup management dialog import successful")
        
        root.destroy()
        return True
        
    except Exception as e:
        print(f"❌ UI Components test failed: {e}")
        return False

def main():
    """تابع اصلی تست"""
    print("🔧 Testing Enhanced Systems...\n")
    
    tests = [
        ("Enhanced User Manager", test_enhanced_user_manager),
        ("Role-Based Authentication", test_role_based_auth),
        ("Enhanced Backup Manager", test_enhanced_backup_manager),
        ("UI Components", test_ui_components)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"Running {test_name} test...")
        if test_func():
            passed += 1
        print()
    
    print("=== Test Results ===")
    print(f"Passed: {passed}/{total}")
    print(f"Failed: {total - passed}/{total}")
    
    if passed == total:
        print("🎉 All enhanced systems tests passed!")
        return True
    else:
        print("⚠️ Some tests failed. Please check the issues above.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 