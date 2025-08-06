# راهنمای سیستم ثبت خطاها و پیام‌ها
## Error & Message Logging System Guide

---

## 📋 فهرست مطالب

1. [معرفی](#معرفی)
2. [ویژگی‌ها](#ویژگی‌ها)
3. [نصب و راه‌اندازی](#نصب-و-راه‌اندازی)
4. [استفاده از سیستم](#استفاده-از-سیستم)
5. [انواع لاگ‌ها](#انواع-لاگ‌ها)
6. [نمایشگر لاگ‌ها](#نمایشگر-لاگ‌ها)
7. [مثال‌های کاربردی](#مثال‌های-کاربردی)
8. [تنظیمات پیشرفته](#تنظیمات-پیشرفته)

---

## 🎯 معرفی

سیستم ثبت خطاها و پیام‌ها یک ابزار پیشرفته برای ثبت، دسته‌بندی و تحلیل تمام خطاها، پیام‌های کاربری و رویدادهای سیستم است. این سیستم به شما کمک می‌کند تا:

- **تمام خطاها را به صورت ساختاریافته ثبت کنید**
- **پیام‌های نمایش داده شده به کاربر را رصد کنید**
- **رویدادهای مهم سیستم را دنبال کنید**
- **گزارش‌های تفصیلی از مشکلات تولید کنید**
- **مشکلات را سریع‌تر شناسایی و رفع کنید**

---

## ✨ ویژگی‌ها

### 🔍 ثبت پیشرفته
- ثبت خطاها با سطوح مختلف شدت (Critical, High, Medium, Low)
- ثبت پیام‌های کاربری (Error, Warning, Info, Success)
- ثبت رویدادهای سیستم و اطلاعات Debug
- ثبت اطلاعات کامل شامل فایل، خط، تابع و Stack Trace

### 📊 دسته‌بندی و تحلیل
- دسته‌بندی بر اساس کامپوننت (UI, Database, Auth, etc.)
- تحلیل آماری خطاها
- جستجو و فیلتر پیشرفته
- نمایش روند خطاها در زمان

### 🖥️ رابط کاربری گرافیکی
- نمایشگر پیشرفته لاگ‌ها
- فیلترهای قدرتمند
- نمایش جزئیات کامل هر لاگ
- صادرات گزارش‌ها

### 💾 ذخیره‌سازی چندگانه
- فایل‌های لاگ جداگانه برای هر نوع
- فرمت JSON برای پردازش خودکار
- گزارش‌های متنی قابل خواندن
- پشتیبان‌گیری خودکار

---

## 🚀 نصب و راه‌اندازی

### 1. فایل‌های مورد نیاز
```
error_logger.py          # هسته سیستم logging
error_log_viewer.py      # نمایشگر گرافیکی
test_error_logging.py    # فایل تست
```

### 2. وابستگی‌ها
```python
import logging
import json
import traceback
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from pathlib import Path
```

### 3. راه‌اندازی اولیه
```python
# Import کردن سیستم
from error_logger import (
    log_error, log_user_message, log_system_event, log_debug,
    ErrorSeverity, MessageType, get_error_summary
)

# سیستم به صورت خودکار راه‌اندازی می‌شود
```

---

## 📝 استفاده از سیستم

### ثبت خطا
```python
from error_logger import log_error, ErrorSeverity

# خطای ساده
log_error("خطا در دیتابیس", "اتصال برقرار نشد")

# خطای کامل
log_error(
    title="خطای بحرانی",
    message="سرور دیتابیس در دسترس نیست",
    severity=ErrorSeverity.CRITICAL,
    component="database",
    user="admin",
    context={"server": "db01", "port": 5432},
    error_code="DB_CONNECTION_FAILED"
)
```

### ثبت پیام کاربری
```python
from error_logger import log_user_message, MessageType

# پیام موفقیت
log_user_message(
    title="ورود موفق",
    message="کاربر با موفقیت وارد شد",
    message_type=MessageType.SUCCESS,
    user="john_doe",
    user_action="login_success"
)

# پیام خطا
log_user_message(
    title="خطا",
    message="رمز عبور اشتباه است",
    message_type=MessageType.ERROR,
    user="jane_doe",
    user_action="login_failed"
)
```

### ثبت رویداد سیستم
```python
from error_logger import log_system_event

log_system_event(
    event="سیستم راه‌اندازی شد",
    details={"version": "2.1.0", "startup_time": "2.3s"},
    component="core",
    user="system"
)
```

### ثبت اطلاعات Debug
```python
from error_logger import log_debug

log_debug(
    message="پردازش درخواست کاربر",
    context={"user_id": 123, "action": "search", "duration": "0.5s"},
    component="api"
)
```

---

## 📂 انواع لاگ‌ها

### 1. لاگ خطاها (`error_tracker.log`)
```json
{
  "timestamp": "2025-01-15T10:30:45",
  "message_type": "error",
  "severity": "critical",
  "title": "خطای دیتابیس",
  "message": "اتصال قطع شد",
  "component": "database",
  "user": "admin",
  "function_name": "connect_db",
  "line_number": 45,
  "file_name": "database.py",
  "stack_trace": "...",
  "context": {"server": "db01"}
}
```

### 2. لاگ پیام‌های کاربری (`user_messages.log`)
```json
{
  "timestamp": "2025-01-15T10:31:00",
  "message_type": "success",
  "title": "عملیات موفق",
  "message": "فایل آپلود شد",
  "user": "user123",
  "user_action": "file_upload",
  "context": {"filename": "document.pdf", "size": "2MB"}
}
```

### 3. لاگ رویدادهای سیستم (`system_events.log`)
```json
{
  "timestamp": "2025-01-15T10:32:00",
  "message_type": "system_event",
  "title": "System Event",
  "message": "پشتیبان‌گیری تکمیل شد",
  "component": "backup",
  "context": {"backup_size": "1.2GB", "duration": "5min"}
}
```

### 4. لاگ اطلاعات Debug (`debug_info.log`)
```json
{
  "timestamp": "2025-01-15T10:33:00",
  "message_type": "debug",
  "title": "Debug Info",
  "message": "متغیر session تنظیم شد",
  "component": "session",
  "context": {"session_id": "abc123", "user": "testuser"}
}
```

---

## 🖥️ نمایشگر لاگ‌ها

### راه‌اندازی نمایشگر
```python
from error_log_viewer import show_error_log_viewer

# نمایش نمایشگر
viewer = show_error_log_viewer()
```

### ویژگی‌های نمایشگر
- **فیلتر بر اساس شدت**: Critical, High, Medium, Low
- **فیلتر بر اساس نوع**: Error, Warning, Info, Success
- **فیلتر بر اساس کامپوننت**: Database, UI, Auth, etc.
- **جستجوی متنی**: در عنوان و پیام لاگ‌ها
- **نمایش جزئیات**: Stack trace, Context, اطلاعات کامل
- **صادرات گزارش**: فرمت‌های Text و JSON

### کلیدهای میانبر
- `F5`: بروزرسانی لاگ‌ها
- `Ctrl+E`: صادرات گزارش
- `Ctrl+C`: پاک کردن لاگ‌ها
- `Ctrl+F`: فعال کردن جستجو

---

## 💡 مثال‌های کاربردی

### 1. ثبت خطای احراز هویت
```python
def authenticate_user(username, password):
    try:
        # کد احراز هویت
        if not validate_credentials(username, password):
            log_error(
                title="خطا در احراز هویت",
                message=f"کاربر {username} با رمز عبور اشتباه تلاش کرد",
                severity=ErrorSeverity.HIGH,
                component="auth",
                user=username,
                context={"ip": get_client_ip(), "attempt_count": get_failed_attempts(username)}
            )
            return False
        return True
    except Exception as e:
        log_error(
            title="خطای سیستم احراز هویت",
            message=str(e),
            severity=ErrorSeverity.CRITICAL,
            component="auth",
            user=username,
            include_stack=True
        )
        return False
```

### 2. ثبت عملیات کاربری
```python
def save_document(user, document):
    try:
        # ذخیره سند
        result = database.save(document)
        
        log_user_message(
            title="ذخیره موفق",
            message=f"سند '{document.title}' ذخیره شد",
            message_type=MessageType.SUCCESS,
            user=user.username,
            user_action="document_saved",
            context={"document_id": result.id, "size": len(document.content)}
        )
        
        return result
    except Exception as e:
        log_error(
            title="خطا در ذخیره سند",
            message=str(e),
            severity=ErrorSeverity.MEDIUM,
            component="document",
            user=user.username,
            context={"document_title": document.title}
        )
        raise
```

### 3. ثبت رویدادهای سیستم
```python
def system_startup():
    start_time = time.time()
    
    try:
        # راه‌اندازی سیستم
        initialize_database()
        load_configurations()
        start_services()
        
        startup_duration = time.time() - start_time
        
        log_system_event(
            event="سیستم با موفقیت راه‌اندازی شد",
            details={
                "version": get_app_version(),
                "startup_time": f"{startup_duration:.2f}s",
                "services_count": len(get_active_services()),
                "memory_usage": get_memory_usage()
            },
            component="core"
        )
        
    except Exception as e:
        log_error(
            title="خطا در راه‌اندازی سیستم",
            message=str(e),
            severity=ErrorSeverity.CRITICAL,
            component="core",
            include_stack=True
        )
        raise
```

---

## ⚙️ تنظیمات پیشرفته

### تنظیم مسیر لاگ‌ها
```python
from error_logger import ErrorLogger

# ایجاد logger با مسیر سفارشی
custom_logger = ErrorLogger(log_dir="custom_logs")
```

### تنظیم حداکثر لاگ‌های حافظه
```python
# تغییر حداکثر لاگ‌های نگهداری شده در حافظه
error_logger.max_recent_errors = 500
```

### تنظیم سطح logging
```python
import logging

# تنظیم سطح logging برای فایل‌های مختلف
error_logger.error_logger.setLevel(logging.ERROR)
error_logger.debug_logger.setLevel(logging.DEBUG)
```

### فیلتر کردن لاگ‌ها
```python
# جستجوی لاگ‌ها با معیارهای مختلف
filtered_logs = error_logger.search_errors(
    keyword="دیتابیس",
    component="database",
    severity="critical",
    user="admin",
    start_time="2025-01-15T00:00:00",
    end_time="2025-01-15T23:59:59"
)
```

---

## 📊 تحلیل و گزارش‌گیری

### دریافت آمار کلی
```python
from error_logger import get_error_summary

summary = get_error_summary()
print(f"تعداد کل خطاها: {summary['total_errors']}")
print(f"خطاهای بحرانی: {summary['critical_errors']}")
```

### تولید گزارش تفصیلی
```python
from error_logger import generate_error_report

# تولید گزارش متنی
report_file = generate_error_report()
print(f"گزارش در {report_file} ذخیره شد")

# تولید گزارش با نام سفارشی
custom_report = generate_error_report("my_report.txt")
```

### صادرات لاگ‌ها به JSON
```python
import json

# دریافت لاگ‌های اخیر
recent_logs = error_logger.get_recent_errors(100)

# ذخیره در فایل JSON
with open("logs_export.json", "w", encoding="utf-8") as f:
    json.dump(recent_logs, f, ensure_ascii=False, indent=2)
```

---

## 🔧 ادغام با برنامه موجود

### جایگزینی messagebox های قدیمی
```python
# قبل
messagebox.showerror("خطا", "مشکلی پیش آمد")

# بعد
show_error_message("خطا", "مشکلی پیش آمد", user=current_user)
```

### ثبت خطاهای Exception
```python
try:
    # کد برنامه
    risky_operation()
except Exception as e:
    log_error(
        title="خطای غیرمنتظره",
        message=str(e),
        severity=ErrorSeverity.HIGH,
        component="operation",
        include_stack=True
    )
    show_error_message("خطا", "عملیات ناموفق بود")
```

---

## 🎯 بهترین روش‌ها

### 1. انتخاب سطح شدت مناسب
- **Critical**: خطاهایی که سیستم را متوقف می‌کنند
- **High**: خطاهای مهم که عملکرد را تحت تأثیر قرار می‌دهند
- **Medium**: خطاهای متوسط که قابل رفع هستند
- **Low**: هشدارها و مشکلات جزئی

### 2. ارائه اطلاعات کامل
```python
# خوب: اطلاعات کامل
log_error(
    title="خطا در بارگذاری فایل",
    message=f"فایل {filename} یافت نشد",
    component="file_handler",
    user=current_user,
    context={"filename": filename, "path": filepath, "size_expected": expected_size}
)

# بد: اطلاعات ناکافی
log_error("خطا", "فایل یافت نشد")
```

### 3. استفاده از Context
```python
# اطلاعات مفید در context
log_error(
    title="خطای دیتابیس",
    message="Query ناموفق",
    context={
        "query": sql_query,
        "parameters": query_params,
        "execution_time": execution_time,
        "affected_rows": row_count
    }
)
```

---

## 🚨 نکات امنیتی

### 1. عدم ثبت اطلاعات حساس
```python
# خطر امنیتی - رمز عبور در لاگ
log_error("خطا", f"ورود ناموفق برای {username} با رمز {password}")

# امن - بدون رمز عبور
log_error(
    title="خطا در احراز هویت",
    message=f"ورود ناموفق برای کاربر {username}",
    context={"ip": client_ip, "attempt_number": attempt_count}
)
```

### 2. محدود کردن دسترسی به لاگ‌ها
```python
# تنها کاربران مجاز دسترسی داشته باشند
if user.role in ['admin', 'developer']:
    show_error_log_viewer()
else:
    show_error_message("خطا", "دسترسی غیرمجاز")
```

---

## 🔍 عیب‌یابی

### مشکلات رایج

#### 1. سیستم logging کار نمی‌کند
```python
# بررسی import
try:
    from error_logger import log_error
    print("✅ سیستم logging در دسترس است")
except ImportError:
    print("❌ خطا در import سیستم logging")
```

#### 2. فایل‌های لاگ ایجاد نمی‌شوند
```python
# بررسی مجوزهای پوشه
import os
log_dir = "logs"
if not os.path.exists(log_dir):
    os.makedirs(log_dir)
    print(f"✅ پوشه {log_dir} ایجاد شد")
```

#### 3. نمایشگر لاگ باز نمی‌شود
```python
# بررسی tkinter
try:
    import tkinter as tk
    root = tk.Tk()
    root.destroy()
    print("✅ tkinter در دسترس است")
except ImportError:
    print("❌ tkinter نصب نیست")
```

---

## 📞 پشتیبانی

برای مشکلات و سوالات:
1. فایل `test_error_logging.py` را اجرا کنید
2. لاگ‌های سیستم را بررسی کنید
3. گزارش خطا تولید کنید
4. با تیم توسعه تماس بگیرید

---

## 📈 آینده و بهبودها

### ویژگی‌های در دست توسعه
- [ ] ارسال هشدار ایمیل برای خطاهای بحرانی
- [ ] ادغام با سیستم‌های مانیتورینگ خارجی
- [ ] نمودارهای تحلیلی در نمایشگر
- [ ] فیلترهای زمانی پیشرفته
- [ ] صادرات به فرمت‌های مختلف (Excel, CSV)
- [ ] سیستم notification در زمان واقعی

---

**نسخه مستندات**: 1.0  
**تاریخ آخرین بروزرسانی**: ۱۴۰۴/۰۵/۰۹  
**سازگار با**: Python 3.7+, Tkinter
