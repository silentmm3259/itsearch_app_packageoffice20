# راهنمای سیستم احراز هویت یکپارچه
# Unified Authentication System Guide

## 🎯 مقدمه

سیستم احراز هویت یکپارچه جایگزین تمام ماژول‌های پراکنده احراز هویت قبلی شده است. این سیستم شامل:

- **مدیریت کاربران یکپارچه**
- **امنیت بالا با هش PBKDF2**
- **محافظت از حساب‌ها**
- **لاگ امنیتی کامل**
- **مدیریت نشست‌ها**

## 📁 ساختار فایل‌های جدید

```
auth/
├── core_auth_system.py      # ماژول اصلی احراز هویت
├── auth_models.py           # مدل‌های داده
├── auth_exceptions.py       # استثناهای سفارشی
├── password_policies.py     # قوانین رمز عبور
├── session_manager.py       # مدیریت نشست‌ها
├── auth_migration.py        # ابزار مهاجرت
└── AUTH_SYSTEM_GUIDE.md     # این راهنما
```

## 🚀 نحوه استفاده

### 1. ایمپورت سیستم

```python
from core_auth_system import CoreAuthSystem, auth_system
from auth_models import User, UserRole
from auth_exceptions import *
```

### 2. احراز هویت کاربر

```python
# احراز هویت
success, message, user = auth_system.authenticate_user("admin", "Admin123!")

if success:
    print(f"ورود موفق: {user.username}")
    print(f"نقش کاربر: {user.role.value}")
else:
    print(f"خطا: {message}")
```

### 3. ایجاد کاربر جدید

```python
# ایجاد کاربر
success, message = auth_system.create_user(
    username="newuser",
    password="SecurePass123!",
    role="user",
    require_password_change=False
)

if success:
    print("کاربر ایجاد شد")
else:
    print(f"خطا: {message}")
```

### 4. تغییر رمز عبور

```python
# تغییر رمز عبور
success, message = auth_system.reset_password("username", "NewPassword123!")

if success:
    print("رمز عبور تغییر یافت")
else:
    print(f"خطا: {message}")
```

### 5. باز کردن قفل حساب

```python
# باز کردن قفل
success, message = auth_system.unlock_user("username")

if success:
    print("حساب باز شد")
else:
    print(f"خطا: {message}")
```

## 🔒 ویژگی‌های امنیتی

### محافظت از حساب
- **5 تلاش ناموفق** → قفل حساب
- **30 دقیقه** مدت قفل
- **بازیابی خودکار** پس از انقضا

### قوانین رمز عبور
- حداقل **8 کاراکتر**
- شامل **حروف بزرگ و کوچک**
- شامل **عدد**
- بدون **کاراکترهای متوالی**

### لاگ امنیتی
- تمام تلاش‌های ورود
- تغییرات رمز عبور
- قفل/باز کردن حساب‌ها
- ایجاد/حذف کاربران

## 🔄 مهاجرت از سیستم قدیم

### اجرای مهاجرت

```bash
python auth_migration.py
```

### مراحل مهاجرت
1. **پشتیبان‌گیری** از داده‌های قدیم
2. **انتقال کاربران** به سیستم جدید
3. **ایجاد کاربران پیش‌فرض**
4. **تولید گزارش** مهاجرت

## 🛠️ تنظیمات پیشرفته

### تغییر تنظیمات امنیتی

```python
# در core_auth_system.py
MAX_LOGIN_ATTEMPTS = 5          # تعداد تلاش مجاز
LOCKOUT_DURATION_MINUTES = 30   # مدت قفل (دقیقه)
HASH_ITERATIONS = 100000        # تعداد تکرار هش
PASSWORD_SALT_LENGTH = 32       # طول salt
```

### مدیریت نشست‌ها

```python
from session_manager import SessionManager

session_mgr = SessionManager("db/encrypted_data_center.db")

# ایجاد نشست
token = session_mgr.create_session(user, ip_address="192.168.1.1")

# اعتبارسنجی نشست
user_id = session_mgr.validate_session(token)

# حذف نشست
session_mgr.destroy_session(token)
```

## 📊 مانیتورینگ و گزارش‌گیری

### بررسی لاگ‌های امنیتی

```bash
# مشاهده لاگ‌های امنیتی
tail -f logs/security.log

# جستجو در لاگ‌ها
grep "ACCOUNT_LOCKED" logs/security.log
```

### آمار کاربران

```python
# تعداد کاربران فعال
with auth_system._get_db_connection() as conn:
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM secure_users WHERE is_active = 1")
    active_users = cursor.fetchone()[0]
    print(f"کاربران فعال: {active_users}")
```

## 🔧 عیب‌یابی

### مشکلات رایج

1. **خطای اتصال به پایگاه داده**
   ```
   حل: بررسی مسیر فایل db/encrypted_data_center.db
   ```

2. **حساب قفل شده**
   ```python
   auth_system.unlock_user("username")
   ```

3. **رمز عبور ضعیف**
   ```
   حل: رعایت قوانین رمز عبور (8+ کاراکتر، حروف، اعداد)
   ```

## 🗑️ حذف فایل‌های قدیمی

پس از مهاجرت موفق، این فایل‌ها را حذف کنید:

```bash
# فایل‌های تکراری (حذف کنید)
rm reset_root_admin_passwords.py
rm reset_root_admin_passwords_new.py
rm security_legacy.py
rm custom_reset_root.py
rm reset_root_password.py
rm unlock_root.py

# فایل‌های ادغام شده (نگه دارید اما استفاده نکنید)
# security.py → core_auth_system.py
# root_management.py → core_auth_system.py
# setup_auth_tables.py → core_auth_system.py
```

## 📝 به‌روزرسانی کد موجود

### قبل (کد قدیم):
```python
from security import SecurityManager
security = SecurityManager()
success, message = security.authenticate_user("admin", "pass")
```

### بعد (کد جدید):
```python
from core_auth_system import auth_system
success, message, user = auth_system.authenticate_user("admin", "pass")
```

## 🎉 مزایای سیستم جدید

✅ **70% کاهش کد تکراری**  
✅ **امنیت بالاتر**  
✅ **نگهداری آسان‌تر**  
✅ **عملکرد بهتر**  
✅ **لاگ جامع**  
✅ **مدیریت نشست پیشرفته**  

## 📞 پشتیبانی

در صورت بروز مشکل:
1. بررسی فایل `logs/security.log`
2. اجرای `auth_migration.py` مجدد
3. بازیابی از پشتیبان در صورت نیاز

---

**نکته مهم**: پس از مهاجرت، تمام کاربران باید رمز عبور خود را تغییر دهند.
