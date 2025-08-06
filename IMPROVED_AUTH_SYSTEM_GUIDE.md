# راهنمای سیستم احراز هویت بهبود یافته

## خلاصه بهبودها

سیستم احراز هویت شما به طور کامل بازسازی و بهبود یافته است. مشکلات اصلی حل شده و امنیت به طور قابل توجهی افزایش یافته است.

## 🔧 مشکلات حل شده

### 1. **حذف رمزهای هاردکد شده**
- ✅ تمام رمزهای عبور هاردکد شده از `security.py` حذف شدند
- ✅ سیستم دیگر به رمزهای ثابت در کد متکی نیست
- ✅ امنیت کدبیس به طور قابل توجهی بهبود یافت

### 2. **یکپارچه‌سازی سیستم احراز هویت**
- ✅ `core_auth_system.py` به عنوان سیستم اصلی احراز هویت
- ✅ `security.py` به wrapper امن تبدیل شد
- ✅ `user_manager.py` برای استفاده از سیستم یکپارچه بهبود یافت
- ✅ تکرار کد حذف شد

### 3. **بهبود امنیت**
- ✅ سیاست‌های قوی رمز عبور پیاده‌سازی شد
- ✅ سیستم قفل حساب کاربری بعد از تلاش‌های ناموفق
- ✅ Hash و Salt امن برای رمزهای عبور
- ✅ مدیریت نشست با JWT
- ✅ Logging امنیتی پیشرفته

## 📁 فایل‌های کلیدی

### فایل‌های اصلی
- `core_auth_system.py` - سیستم اصلی احراز هویت
- `security.py` - Wrapper امن (بهبود یافته)
- `user_manager.py` - مدیریت کاربران (بهبود یافته)
- `session_manager.py` - مدیریت نشست‌ها
- `auth_config.py` - پیکربندی یکپارچه

### فایل‌های جدید
- `auth_system_migration.py` - انتقال داده‌ها
- `test_auth_system.py` - تست‌های جامع
- `auth_models.py` - مدل‌های داده
- `auth_exceptions.py` - استثناهای سفارشی

## 🚀 استفاده از سیستم جدید

### 1. **ایجاد کاربر جدید**
```python
from core_auth_system import auth_system

# ایجاد کاربر
success, message = auth_system.create_user(
    username="new_user",
    password="SecurePass123!",
    role="user",
    require_password_change=True
)

if success:
    print("کاربر با موفقیت ایجاد شد")
else:
    print(f"خطا: {message}")
```

### 2. **احراز هویت کاربر**
```python
try:
    user = auth_system.authenticate_user("username", "password")
    print(f"ورود موفق: {user.username}")
except AuthenticationError as e:
    print(f"خطا در احراز هویت: {e}")
except AccountLockedError:
    print("حساب کاربری قفل شده است")
```

### 3. **مدیریت نشست**
```python
from session_manager import SessionManager

session_manager = SessionManager("db/encrypted_data_center.db")

# ایجاد نشست
token = session_manager.create_session(user)

# اعتبارسنجی نشست
session_user = session_manager.validate_session(token)
```

### 4. **استفاده از UserManager**
```python
from user_manager import UserManager

user_manager = UserManager()

# ایجاد کاربر
success, message = user_manager.create_user(
    username="test_user",
    password="TestPass123!",
    role="user"
)

# تغییر رمز عبور
success, message = user_manager.update_user_password(
    username="test_user",
    new_password="NewPass456!"
)
```

## 🔒 ویژگی‌های امنیتی

### سیاست رمز عبور
- **حداقل طول**: 8 کاراکتر
- **حداکثر طول**: 128 کاراکتر
- **الزامات**: حروف بزرگ، کوچک، اعداد، کاراکترهای ویژه
- **تاریخچه**: 5 رمز عبور قبلی ذخیره می‌شود

### امنیت حساب
- **حداکثر تلاش**: 5 تلاش ناموفق
- **مدت قفل**: 30 دقیقه
- **Hash Algorithm**: PBKDF2 با SHA-256
- **تکرار Hash**: 100,000 بار

### مدیریت نشست
- **مدت زمان نشست**: 8 ساعت
- **JWT Algorithm**: HS256
- **Auto cleanup**: هر 24 ساعت

## 📊 پیکربندی

### تنظیمات محیط
```python
# Development
export AUTH_ENV=development

# Production  
export AUTH_ENV=production
export JWT_SECRET_KEY=your-secret-key
export AUTH_DB_PATH=/secure/path/to/db
```

### پیکربندی سفارشی
```python
from auth_config import get_config

# دریافت پیکربندی
config = get_config('production')

# تغییر تنظیمات
config.PASSWORD_MIN_LENGTH = 12
config.SESSION_TIMEOUT_HOURS = 4
```

## 🔄 Migration

### اجرای Migration
```bash
python auth_system_migration.py
```

### بررسی نتایج
- فایل گزارش: `migration_report_YYYYMMDD_HHMMSS.txt`
- فایل Log: `migration_YYYYMMDD_HHMMSS.log`
- Backup: `migration_backups/auth_backup_YYYYMMDD_HHMMSS.db`

## 🧪 تست سیستم

### اجرای تست‌ها
```bash
python test_auth_system.py
```

### انواع تست‌ها
- **Unit Tests**: تست اجزای جداگانه
- **Integration Tests**: تست کل سیستم
- **Security Tests**: تست امنیت و SQL injection
- **Performance Tests**: تست عملکرد

## 📝 Logging

### فایل‌های Log
- `logs/auth_system.log` - لاگ‌های اصلی
- `logs/migration.log` - لاگ‌های migration
- `logs/security.log` - لاگ‌های امنیتی

### سطوح Log
- **DEBUG**: اطلاعات تفصیلی
- **INFO**: اطلاعات عمومی
- **WARNING**: هشدارها
- **ERROR**: خطاها
- **CRITICAL**: خطاهای حیاتی

## 🛠️ عیب‌یابی

### مشکلات رایج

#### 1. خطای Import
```python
# اگر core_auth_system import نمی‌شود
pip install -r requirements.txt
```

#### 2. خطای Database
```python
# بررسی مسیر دیتابیس
from auth_config import auth_config
print(auth_config.get_db_path())
```

#### 3. مشکل Migration
```python
# بررسی backup
ls migration_backups/
```

### بررسی وضعیت سیستم
```python
from core_auth_system import auth_system

# بررسی اتصال دیتابیس
try:
    with auth_system._get_db_connection() as conn:
        print("اتصال دیتابیس موفق")
except Exception as e:
    print(f"خطا در اتصال: {e}")
```

## 🔮 ویژگی‌های آینده

### برنامه‌ریزی شده
- [ ] Two-Factor Authentication (2FA)
- [ ] IP Whitelisting
- [ ] Advanced Rate Limiting
- [ ] OAuth Integration
- [ ] LDAP Support
- [ ] Audit Trail
- [ ] Password Complexity Analyzer

### بهبودهای پیشنهادی
- [ ] Redis برای Session Storage
- [ ] Encryption برای Sensitive Data
- [ ] API Rate Limiting
- [ ] Real-time Security Monitoring

## 📞 پشتیبانی

### مشکلات امنیتی
اگر مشکل امنیتی پیدا کردید، فوراً گزارش دهید.

### گزارش باگ
برای گزارش باگ، اطلاعات زیر را ارائه دهید:
- نسخه سیستم
- پیام خطا کامل
- مراحل تکرار مشکل
- فایل‌های Log مربوطه

## 📋 Checklist پس از نصب

- [ ] Migration با موفقیت اجرا شد
- [ ] تست‌ها پاس می‌شوند
- [ ] کاربران پیش‌فرض ایجاد شدند
- [ ] Logging فعال است
- [ ] Backup ایجاد شد
- [ ] پیکربندی تأیید شد
- [ ] مستندات مطالعه شد

---

**نکته مهم**: تمام کاربران باید در اولین ورود رمز عبور خود را تغییر دهند.

**امنیت**: هرگز رمزهای عبور را در کد هاردکد نکنید و همیشه از متغیرهای محیطی استفاده کنید.
