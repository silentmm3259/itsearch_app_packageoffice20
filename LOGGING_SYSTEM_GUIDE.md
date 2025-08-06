# سیستم لاگینگ جامع - راهنمای کامل

## مقدمه

سیستم لاگینگ جامع برای برنامه IT Search پیاده‌سازی شده است که شامل ثبت خطاها، عملیات کاربر، عملیات دیتابیس و لاگ‌های عمومی برای هر ماژول می‌باشد.

## ساختار فایل‌های لاگ

### مسیر فایل‌ها
تمام فایل‌های لاگ در پوشه `LOG/` قرار دارند:

```
LOG/
├── room_entry.log          # لاگ‌های ماژول اتاق
├── dc_entry.log           # لاگ‌های ماژول دیتاسنتر
├── ip_range_entry.log     # لاگ‌های ماژول IP
├── errors.log             # لاگ‌های خطا (ساختاریافته)
├── user_actions.log       # لاگ‌های عملیات کاربر
├── database.log           # لاگ‌های عملیات دیتابیس
├── itsearch.log           # لاگ‌های اصلی برنامه
└── itsearch_main.log      # لاگ‌های برنامه اصلی
```

## انواع لاگ‌ها

### 1. لاگ‌های خطا (Errors)
- **فایل**: `LOG/errors.log`
- **هدف**: ثبت خطاهای ساختاریافته با جزئیات کامل
- **فرمت**: JSON با اطلاعات کامل خطا

```python
log_error(error_logger, "validation_error", "Invalid room number format", {
    "room_number": "123",
    "module": "room_entry",
    "timestamp": "2025-06-28T16:59:02"
})
```

### 2. لاگ‌های عملیات کاربر (User Actions)
- **فایل**: `LOG/user_actions.log`
- **هدف**: ثبت تمام عملیات کاربران
- **فرمت**: JSON با جزئیات عملیات

```python
log_user_action(user_logger, "submit_room_form", {
    "floor": "3",
    "corridor": "2", 
    "room_number": "321",
    "switch_number": "123",
    "port_number": "10"
})
```

### 3. لاگ‌های عملیات دیتابیس (Database Operations)
- **فایل**: `LOG/database.log`
- **هدف**: ثبت تمام عملیات دیتابیس
- **فرمت**: JSON با جزئیات عملیات

```python
log_database_operation(db_logger, "insert_room", "Room inserted successfully", {
    "room_number": "321",
    "switch_number": "123",
    "port_number": "10",
    "data_center_number": "1"
})
```

### 4. لاگ‌های ماژول‌ها (Module Logs)
- **فایل‌ها**: `room_entry.log`, `dc_entry.log`, `ip_range_entry.log`
- **هدف**: ثبت لاگ‌های عمومی هر ماژول
- **فرمت**: متن ساده با timestamp

## پیاده‌سازی در ماژول‌ها

### 1. ماژول Room Entry (`room_entry.py`)

```python
# Setup comprehensive logging
loggers = setup_logging()
room_logger = logging.getLogger('room_entry')
error_logger = logging.getLogger('errors')
user_logger = logging.getLogger('user_actions')
db_logger = logging.getLogger('database')

# در متد submit
log_user_action(user_logger, "submit_room_form", {
    "floor": floor,
    "corridor": corridor,
    "room_number": room_number,
    "switch_number": switch_number,
    "port_number": port_number
})

# در صورت خطا
log_error(error_logger, "validation_error", "Missing required fields", {
    "floor": floor,
    "corridor": corridor,
    "room_number": room_number
})
```

### 2. ماژول Data Center Entry (`dc_entry.py`)

```python
# Setup comprehensive logging
loggers = setup_logging()
dc_logger = logging.getLogger('dc_entry')
error_logger = logging.getLogger('errors')
user_logger = logging.getLogger('user_actions')
db_logger = logging.getLogger('database')

# در متد submit
log_user_action(user_logger, "submit_hq_form", {
    "floor": floor,
    "corridor": corridor,
    "dc_number": dc_number,
    "rack_name": rack_name,
    "switch_number_input": switch_number_input
})
```

### 3. ماژول IP Range Entry (`ip_range_entry.py`)

```python
# Setup comprehensive logging
loggers = setup_logging()
ip_logger = logging.getLogger('ip_range_entry')
error_logger = logging.getLogger('errors')
user_logger = logging.getLogger('user_actions')
db_logger = logging.getLogger('database')
```

## توابع لاگینگ

### 1. `setup_logging()`
- **هدف**: راه‌اندازی سیستم لاگینگ جامع
- **خروجی**: دیکشنری از logger ها

### 2. `log_error(logger, error_type, message, details)`
- **پارامترها**:
  - `logger`: logger مورد نظر
  - `error_type`: نوع خطا (مثل validation_error, database_error)
  - `message`: پیام خطا
  - `details`: جزئیات خطا (دیکشنری)

### 3. `log_user_action(logger, action, details)`
- **پارامترها**:
  - `logger`: logger مورد نظر
  - `action`: نوع عملیات
  - `details`: جزئیات عملیات (دیکشنری)

### 4. `log_database_operation(logger, operation, message, details)`
- **پارامترها**:
  - `logger`: logger مورد نظر
  - `operation`: نوع عملیات دیتابیس
  - `message`: پیام توضیحی
  - `details`: جزئیات عملیات (دیکشنری)

## انواع خطاهای ثبت شده

### 1. خطاهای اعتبارسنجی (Validation Errors)
- فیلدهای خالی
- فرمت نامعتبر
- محدوده نامعتبر
- تکراری بودن داده

### 2. خطاهای دیتابیس (Database Errors)
- خطاهای SQL
- خطاهای اتصال
- خطاهای تراکنش

### 3. خطاهای غیرمنتظره (Unexpected Errors)
- خطاهای سیستم
- خطاهای حافظه
- خطاهای فایل

## عملیات‌های کاربر ثبت شده

### 1. عملیات فرم
- ارسال فرم
- پاک کردن فرم
- انتخاب فیلدها

### 2. عملیات فایل
- انتخاب عکس
- آپلود فایل
- دانلود قالب

### 3. عملیات جدول
- انتخاب ردیف
- ویرایش ردیف
- حذف ردیف

## عملیات‌های دیتابیس ثبت شده

### 1. عملیات INSERT
- درج رکورد جدید
- درج دسته‌ای

### 2. عملیات UPDATE
- به‌روزرسانی رکورد
- به‌روزرسانی عکس

### 3. عملیات DELETE
- حذف رکورد
- حذف دسته‌ای

### 4. عملیات SELECT
- جستجو
- فیلتر کردن

## مزایای سیستم لاگینگ جامع

### 1. ردیابی کامل
- تمام عملیات کاربر ثبت می‌شود
- خطاها با جزئیات کامل ثبت می‌شوند
- عملیات دیتابیس قابل ردیابی است

### 2. عیب‌یابی آسان
- خطاها به صورت ساختاریافته ثبت می‌شوند
- اطلاعات کامل برای عیب‌یابی موجود است
- لاگ‌ها به صورت جداگانه دسته‌بندی شده‌اند

### 3. امنیت
- تمام عملیات کاربر ثبت می‌شود
- تغییرات دیتابیس قابل ردیابی است
- امکان بازرسی و ممیزی وجود دارد

### 4. عملکرد
- لاگ‌ها به صورت بهینه ثبت می‌شوند
- فایل‌های لاگ به صورت جداگانه مدیریت می‌شوند
- امکان تنظیم سطح لاگینگ وجود دارد

## نحوه استفاده

### 1. در ماژول جدید
```python
from utils import setup_logging, log_error, log_user_action, log_database_operation

# Setup logging
loggers = setup_logging()
module_logger = logging.getLogger('module_name')
error_logger = logging.getLogger('errors')
user_logger = logging.getLogger('user_actions')
db_logger = logging.getLogger('database')

# Log operations
log_user_action(user_logger, "action_name", {"param": "value"})
log_error(error_logger, "error_type", "error_message", {"details": "info"})
log_database_operation(db_logger, "operation", "message", {"details": "info"})
```

### 2. بررسی لاگ‌ها
```bash
# مشاهده لاگ‌های خطا
tail -f LOG/errors.log

# مشاهده لاگ‌های کاربر
tail -f LOG/user_actions.log

# مشاهده لاگ‌های دیتابیس
tail -f LOG/database.log
```

## تست سیستم لاگینگ

برای تست سیستم لاگینگ از اسکریپت `test_comprehensive_logging.py` استفاده کنید:

```bash
python test_comprehensive_logging.py
```

این اسکریپت:
- سیستم لاگینگ را تست می‌کند
- فایل‌های لاگ را بررسی می‌کند
- ماژول‌ها را تست می‌کند
- لاگ‌های تست ایجاد می‌کند

## نتیجه‌گیری

سیستم لاگینگ جامع پیاده‌سازی شده است که شامل:

✅ **لاگینگ خطاهای ساختاریافته** در `errors.log`  
✅ **لاگینگ عملیات کاربر** در `user_actions.log`  
✅ **لاگینگ عملیات دیتابیس** در `database.log`  
✅ **لاگینگ ماژول‌ها** در فایل‌های جداگانه  
✅ **سیستم تست** برای بررسی عملکرد  
✅ **مستندات کامل** برای استفاده  

این سیستم امکان ردیابی کامل، عیب‌یابی آسان و امنیت بالا را فراهم می‌کند. 