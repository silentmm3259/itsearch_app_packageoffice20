# Room Entry Form - تغییرات و بهبودها

## 📋 خلاصه تغییرات

منوی "ENTER ROOM INFORMATION" با منطق جدید و ترتیب فیلدهای بهینه‌سازی شده بازنویسی شد.

## 🔄 ترتیب جدید فیلدها

### 1. **Floor (طبقه)**
- **نوع**: Dropdown (کشویی)
- **مقادیر**: 1 تا 6
- **عملکرد**: انتخاب طبقه

### 2. **Corridor (راهرو)**
- **نوع**: Dropdown (کشویی)
- **مقادیر**: 1 تا 7
- **عملکرد**: انتخاب راهرو

### 3. **Room Number (شماره اتاق)**
- **نوع**: Entry (ورودی)
- **فرمت**: 3 رقمی
- **منطق**: 
  - دو رقم اول: Floor + Corridor (خودکار)
  - رقم سوم: توسط کاربر وارد می‌شود
- **مثال**: Floor=2, Corridor=3 → Room Number = 23X (X توسط کاربر)

### 4. **Data Center Number (شماره دیتاسنتر)**
- **نوع**: Dropdown (کشویی)
- **مقادیر**: 1 تا 9
- **عملکرد**: انتخاب شماره دیتاسنتر

### 5. **Switch Number (شماره سوئیچ)**
- **نوع**: Dropdown (کشویی)
- **منبع**: جدول `datacenters` بر اساس Data Center Number انتخاب شده
- **عملکرد**: نمایش سوئیچ‌های موجود برای دیتاسنتر انتخاب شده
- **پیام خطا**: در صورت عدم وجود داده، پیام مناسب نمایش داده می‌شود

### 6. **Port Number (شماره پورت)**
- **نوع**: Entry (ورودی)
- **محدوده**: 1 تا 48
- **اعتبارسنجی**: فقط اعداد مجاز

### 7. **Photo Path (مسیر عکس)**
- **نوع**: Entry + Button
- **وضعیت**: اختیاری
- **عملکرد**: انتخاب فایل عکس

## ✅ اعتبارسنجی‌های جدید

### Room Number Validation
```python
# بررسی 3 رقمی بودن
if not room_number.isdigit() or len(room_number) != 3:
    # نمایش خطا

# بررسی تطابق با Floor و Corridor
if room_number[0] != floor or room_number[1] != corridor:
    # نمایش خطا
```

### Switch Number Loading
```python
# بارگذاری سوئیچ‌ها از جدول datacenters
SELECT DISTINCT switch_number 
FROM datacenters 
WHERE dc_number = ? 
ORDER BY switch_number
```

### Duplicate Prevention
- بررسی تکراری بودن شماره اتاق
- بررسی تکراری بودن ترکیب Switch + Port

## 🔧 متدهای جدید اضافه شده

### Event Handlers
- `on_floor_change()`: مدیریت تغییر طبقه
- `on_corridor_change()`: مدیریت تغییر راهرو
- `on_room_number_change()`: مدیریت تغییر شماره اتاق
- `on_dc_number_change()`: مدیریت تغییر شماره دیتاسنتر

### Utility Methods
- `update_room_number_prefix()`: به‌روزرسانی پیشوند شماره اتاق
- `load_switch_numbers_for_dc()`: بارگذاری سوئیچ‌ها برای دیتاسنتر

## 🌐 کلیدهای زبان جدید

### English
```python
"click_field_constraint": "Click on any field to see its constraints",
"photo_label": "Photo Path",
"select_photo": "Select Photo",
"bulk_upload": "Bulk Upload",
"update_photo": "Update Photo",
"existing_rooms": "Existing Rooms",
"close": "Close"
```

### Persian
```python
"click_field_constraint": "برای مشاهده محدودیت‌ها روی هر فیلد کلیک کنید",
"photo_label": "مسیر عکس",
"select_photo": "انتخاب عکس",
"bulk_upload": "آپلود گروهی",
"update_photo": "ویرایش عکس",
"existing_rooms": "اتاق‌های موجود",
"close": "بستن"
```

## 🧪 تست و بررسی

### فایل تست: `test_room_form.py`
- تست منطق جدید فیلدها
- بررسی عملکرد Dropdown ها
- تست اعتبارسنجی‌ها
- بررسی بارگذاری سوئیچ‌ها

### سناریوهای تست
1. **انتخاب Floor و Corridor**
2. **Auto-fill شماره اتاق**
3. **انتخاب Data Center Number**
4. **بارگذاری Switch Number**
5. **اعتبارسنجی ورودی‌ها**

## 📊 ساختار دیتابیس

### جدول `rooms`
```sql
CREATE TABLE rooms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_number TEXT NOT NULL,
    switch_number TEXT NOT NULL,
    port_number INTEGER NOT NULL,
    data_center_number TEXT,
    corridor INTEGER NOT NULL,
    floor INTEGER NOT NULL,
    photo_path TEXT,
    UNIQUE(room_number),
    UNIQUE(switch_number, port_number)
)
```

### جدول `datacenters` (مرجع)
```sql
CREATE TABLE datacenters (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    dc_number TEXT NOT NULL,
    floor INTEGER NOT NULL,
    corridor INTEGER NOT NULL,
    rack_name TEXT NOT NULL,
    switch_number TEXT NOT NULL,
    UNIQUE(floor, corridor, dc_number, rack_name, switch_number)
)
```

## 🎯 مزایای تغییرات

1. **کاربرپسندی**: ترتیب منطقی فیلدها
2. **دقت**: Auto-fill شماره اتاق بر اساس Floor و Corridor
3. **یکپارچگی**: ارتباط با داده‌های دیتاسنتر
4. **اعتبارسنجی**: پیشگیری از خطاهای ورودی
5. **تجربه کاربری**: پیام‌های خطای واضح و راهنما

## 🔄 نحوه استفاده

1. **انتخاب Floor و Corridor** از Dropdown ها
2. **شماره اتاق** خودکار پر می‌شود (2 رقم اول)
3. **وارد کردن رقم سوم** شماره اتاق
4. **انتخاب Data Center Number**
5. **انتخاب Switch Number** از لیست بارگذاری شده
6. **وارد کردن Port Number** (1-48)
7. **انتخاب عکس** (اختیاری)
8. **ثبت اطلاعات**

## ⚠️ نکات مهم

- **وابستگی**: Switch Number به داده‌های جدول `datacenters` وابسته است
- **اعتبارسنجی**: شماره اتاق باید با Floor و Corridor مطابقت داشته باشد
- **تکراری**: ترکیب Switch + Port باید یکتا باشد
- **اختیاری**: Photo Path و Data Center Number اختیاری هستند 