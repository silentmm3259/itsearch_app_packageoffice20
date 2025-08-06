#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Enhanced Backup System - تست سیستم پشتیبان‌گیری پیشرفته
"""

from backup_system_core import backup_system
from core_auth_system import auth_system
import os

def test_backup_system():
    """تست سیستم پشتیبان‌گیری"""
    print("🔧 تست سیستم پشتیبان‌گیری پیشرفته")
    print("=" * 50)
    
    # تست اطلاعات کاربر ROOT
    print("\n1️⃣ اطلاعات کاربر ROOT:")
    print("   نام کاربری: ROOT")
    print("   رمز عبور: Root123!")
    
    # تست دسترسی‌های کاربران مختلف
    print("\n2️⃣ تست دسترسی‌های کاربران:")
    
    roles = ["root", "admin", "user"]
    for role in roles:
        sections = backup_system.get_accessible_sections(role)
        print(f"\n   👤 کاربر {role}:")
        for section_id, section_info in sections.items():
            print(f"      {section_info['icon']} {section_info['name']}")
    
    # تست ایجاد پشتیبان
    print("\n3️⃣ تست ایجاد پشتیبان:")
    
    # ایجاد پوشه تست
    os.makedirs("test_backups", exist_ok=True)
    
    # تست پشتیبان‌گیری با کاربر معمولی
    backup_path = "test_backups/test_rooms_backup.backup"
    success, message = backup_system.create_backup("ROOMS", backup_path, "user", "test_user")
    
    if success:
        print(f"   ✅ {message}")
        print(f"   📁 فایل ذخیره شد: {backup_path}")
        
        # نمایش اطلاعات پشتیبان
        info = backup_system.get_backup_info(backup_path)
        if info:
            print(f"   📊 تعداد رکوردها: {info.get('total_records', 0)}")
            print(f"   📅 تاریخ ایجاد: {info.get('created_at', 'نامشخص')}")
    else:
        print(f"   ❌ {message}")
    
    # تست محدودیت دسترسی
    print("\n4️⃣ تست محدودیت دسترسی:")
    
    # کاربر معمولی نمی‌تواند به لاگ‌های امنیتی دسترسی داشته باشد
    success, message = backup_system.create_backup("SECURITY", "test_backups/security_fail.backup", "user", "test_user")
    if not success:
        print(f"   ✅ محدودیت دسترسی کار می‌کند: {message}")
    
    # تست بازگردانی (فقط ROOT)
    print("\n5️⃣ تست بازگردانی (ROOT):")
    
    if os.path.exists(backup_path):
        # تست با کاربر غیر ROOT
        success, message = backup_system.restore_backup(backup_path, "merge", "test_user")
        if not success:
            print(f"   ✅ محدودیت ROOT کار می‌کند: {message}")
        
        # تست با کاربر ROOT
        success, message = backup_system.restore_backup(backup_path, "merge", "ROOT")
        if success:
            print(f"   ✅ بازگردانی ROOT موفق: {message}")
        else:
            print(f"   ⚠️ خطا در بازگردانی: {message}")
    
    print("\n6️⃣ خلاصه ویژگی‌ها:")
    print("   🔹 همه کاربران می‌توانند پشتیبان بگیرند")
    print("   🔹 فقط ROOT می‌تواند پشتیبان بازگردانی کند")
    print("   🔹 دو حالت بازگردانی: جایگزینی و ادغام")
    print("   🔹 کنترل دسترسی بر اساس نقش کاربر")
    print("   🔹 لاگ کامل عملیات")
    
    print("\n✅ تست سیستم پشتیبان‌گیری کامل شد!")

if __name__ == "__main__":
    test_backup_system()
