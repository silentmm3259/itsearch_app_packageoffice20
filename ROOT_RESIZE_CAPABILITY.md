# قابلیت تغییر اندازه فقط برای کاربر ROOT

## توضیحات
این ویژگی به کاربران ROOT اجازه می‌دهد تا اندازه فیلدهای فرم "ENTER ROOM INFORMATION" را با کشیدن موس تغییر دهند.

## ویژگی‌ها

### ✅ فعال برای کاربر ROOT
- تغییر اندازه فیلدها با کشیدن موس
- نمایش tooltip هنگام hover
- تغییر اندازه real-time
- ذخیره تنظیمات

### ❌ غیرفعال برای کاربران عادی
- هیچ قابلیت تغییر اندازه
- بدون tooltip
- فیلدها در اندازه ثابت

## نحوه استفاده

### برای کاربر ROOT:
1. وارد برنامه شوید با نام کاربری `ROOT`
2. به منوی "ENTER ROOM INFORMATION" بروید
3. روی فیلدها hover کنید
4. tooltip نمایش داده می‌شود: "کشیدن برای تغییر اندازه [نام فیلد] (فقط ROOT)"
5. فیلد را با موس بکشید تا اندازه آن تغییر کند

### برای کاربران عادی:
- هیچ قابلیت تغییر اندازه در دسترس نیست
- فیلدها در اندازه پیش‌فرض باقی می‌مانند

## فیلدهای قابل تغییر اندازه

- **Floor** - طبقه
- **Corridor** - راهرو
- **Room Number** - شماره اتاق
- **Data Center** - مرکز داده
- **Switch** - سوئیچ
- **Port** - پورت
- **Patch Panel** - پچ پنل
- **Photo** - عکس

## امنیت

- فقط کاربران با نام کاربری `ROOT` می‌توانند از این قابلیت استفاده کنند
- بررسی امنیتی در سطح کد انجام می‌شود
- لاگ‌گیری کامل برای نظارت بر استفاده

## کد پیاده‌سازی

```python
def add_resize_capability(self, widget, field_name):
    """Add mouse-based resize capability to a widget - Only for ROOT users"""
    try:
        # Only allow resize capability for ROOT users
        if not hasattr(self, 'app') or not self.app or getattr(self.app, 'current_user', None) != 'ROOT':
            logging.info(f"Resize capability not enabled for {field_name} - ROOT access required")
            return
        
        # ... rest of resize functionality
```

## تست

برای تست این قابلیت:
1. فایل `test_root_resize.py` را اجرا کنید
2. تفاوت بین کاربر ROOT و کاربر عادی را مشاهده کنید
3. tooltip ها فقط برای کاربر ROOT نمایش داده می‌شوند

## لاگ‌گیری

تمام فعالیت‌های مربوط به تغییر اندازه در فایل‌های لاگ ثبت می‌شوند:
- `LOG/room_entry.log` - لاگ‌های مربوط به فرم اتاق
- `LOG/user_actions.log` - لاگ‌های فعالیت کاربران 