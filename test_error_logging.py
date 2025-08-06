#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test Error Logging System - تست سیستم ثبت خطاها

تست عملکرد سیستم error logging و نمایشگر لاگ‌ها
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from error_logger import (
    log_error, log_user_message, log_system_event, log_debug,
    ErrorSeverity, MessageType, get_error_summary, generate_error_report
)
from error_log_viewer import show_error_log_viewer
import time

def test_error_logging():
    """تست سیستم error logging"""
    print("🧪 شروع تست سیستم Error Logging...")
    
    # تست انواع مختلف خطا
    print("📝 ثبت خطاهای مختلف...")
    
    # خطای بحرانی
    log_error(
        title="خطای بحرانی در دیتابیس",
        message="اتصال به دیتابیس قطع شده است",
        severity=ErrorSeverity.CRITICAL,
        component="database",
        user="admin",
        context={"connection_attempts": 3, "last_error": "Connection timeout"}
    )
    
    # خطای مهم
    log_error(
        title="خطا در احراز هویت",
        message="کاربر با رمز عبور اشتباه تلاش کرده است",
        severity=ErrorSeverity.HIGH,
        component="auth",
        user="testuser",
        context={"failed_attempts": 5, "ip": "192.168.1.100"}
    )
    
    # خطای متوسط
    log_error(
        title="خطا در بارگذاری فایل",
        message="فایل تصویر یافت نشد",
        severity=ErrorSeverity.MEDIUM,
        component="ui",
        user="user1",
        context={"file_path": "/images/background.jpg"}
    )
    
    # خطای کم اهمیت
    log_error(
        title="هشدار حافظه",
        message="استفاده از حافظه بالا است",
        severity=ErrorSeverity.LOW,
        component="system",
        context={"memory_usage": "85%"}
    )
    
    # پیام‌های کاربری
    print("💬 ثبت پیام‌های کاربری...")
    
    log_user_message(
        title="ورود موفق",
        message="کاربر با موفقیت وارد سیستم شد",
        message_type=MessageType.SUCCESS,
        user="admin",
        user_action="login_success"
    )
    
    log_user_message(
        title="هشدار امنیتی",
        message="تلاش برای دسترسی غیرمجاز شناسایی شد",
        message_type=MessageType.WARNING,
        user="unknown",
        user_action="unauthorized_access_attempt",
        context={"ip": "192.168.1.200", "endpoint": "/admin"}
    )
    
    log_user_message(
        title="اطلاعات سیستم",
        message="پشتیبان‌گیری روزانه تکمیل شد",
        message_type=MessageType.INFO,
        user="system",
        user_action="backup_completed",
        context={"backup_size": "2.5GB", "duration": "15 minutes"}
    )
    
    # رویدادهای سیستم
    print("⚙️ ثبت رویدادهای سیستم...")
    
    log_system_event(
        event="سیستم راه‌اندازی شد",
        details={"version": "2.1.0", "startup_time": "3.2s"},
        component="core",
        user="system"
    )
    
    log_system_event(
        event="بروزرسانی دیتابیس انجام شد",
        details={"from_version": "1.0", "to_version": "1.1", "records_migrated": 1500},
        component="database",
        user="admin"
    )
    
    # اطلاعات debug
    print("🐛 ثبت اطلاعات Debug...")
    
    log_debug(
        message="متغیر session_id تنظیم شد",
        context={"session_id": "abc123", "user": "testuser", "timestamp": time.time()},
        component="session"
    )
    
    log_debug(
        message="پردازش درخواست API",
        context={"endpoint": "/api/rooms", "method": "GET", "response_time": "120ms"},
        component="api"
    )
    
    # نمایش خلاصه
    print("\n📊 خلاصه لاگ‌ها:")
    summary = get_error_summary()
    for key, value in summary.items():
        print(f"  {key}: {value}")
    
    # تولید گزارش
    print("\n📄 تولید گزارش...")
    report_file = generate_error_report()
    print(f"گزارش در فایل ذخیره شد: {report_file}")
    
    print("\n✅ تست سیستم Error Logging تکمیل شد!")
    return True

def test_error_viewer():
    """تست نمایشگر لاگ خطا"""
    print("\n🖥️ راه‌اندازی نمایشگر لاگ خطا...")
    
    try:
        import tkinter as tk
        
        # ایجاد پنجره اصلی
        root = tk.Tk()
        root.withdraw()  # مخفی کردن پنجره اصلی
        
        # نمایش نمایشگر لاگ
        viewer = show_error_log_viewer(root)
        
        print("✅ نمایشگر لاگ خطا راه‌اندازی شد!")
        print("💡 برای بستن نمایشگر، پنجره را ببندید.")
        
        # اجرای حلقه اصلی
        root.mainloop()
        
    except Exception as e:
        print(f"❌ خطا در راه‌اندازی نمایشگر: {e}")
        return False
    
    return True

def main():
    """تابع اصلی تست"""
    print("🚀 شروع تست کامل سیستم Error Logging")
    print("=" * 50)
    
    # تست سیستم logging
    if test_error_logging():
        print("\n" + "=" * 50)
        
        # سوال برای نمایش viewer
        try:
            response = input("\n❓ آیا می‌خواهید نمایشگر لاگ خطا را ببینید؟ (y/n): ")
            if response.lower() in ['y', 'yes', 'بله', '1']:
                test_error_viewer()
        except KeyboardInterrupt:
            print("\n\n👋 تست متوقف شد.")
    
    print("\n🎉 تست کامل تمام شد!")

if __name__ == "__main__":
    main()
