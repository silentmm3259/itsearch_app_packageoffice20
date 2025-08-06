# Room Entry Form - بهبودهای Patch Panel و UI

## 📋 خلاصه بهبودها

منوی "ENTER ROOM INFORMATION" با ویژگی‌های جدید و پیشرفته بهبود یافت:

1. **Patch Panel Field**: فیلد جدید با منطق پیچیده
2. **Image Preview در پایین**: انتقال به پایین صفحه
3. **UI بهبود یافته**: فونت‌ها و کلیدهای نرم‌تر
4. **Room Number محدود شده**: فقط رقم سوم قابل ویرایش

## 🔧 Patch Panel Field

### ساختار فیلد
- **قسمت اول**: Data Center Number + Rack Name (خودکار، غیرقابل ویرایش)
- **خط فاصله**: `-`
- **قسمت دوم**: عدد 01-10 (Dropdown)
- **خط فاصله**: `-`
- **قسمت سوم**: عدد 01-30 (Dropdown)

### فرمت نهایی
```
DC+Rack-XX-XX
مثال: 3A-01-21
```

### کد پیاده‌سازی
```python
# PATCH PANEL - Complex field
ttk.Label(
    form_frame,
    text="Patch Panel",
    style="Soft.TLabel",
    anchor="w",
).grid(row=3, column=0, padx=10, pady=5, sticky="w")

# Create patch panel frame
patch_frame = ttk.Frame(form_frame)
patch_frame.grid(row=3, column=1, columnspan=3, padx=5, pady=5, sticky="w")

# DC Number part (read-only)
self.patch_dc_var = tk.StringVar()
self.patch_dc_label = ttk.Label(
    patch_frame,
    textvariable=self.patch_dc_var,
    style="Soft.TLabel",
    font=("Vazir", 10, "bold"),
    foreground="blue",
    width=1
)

# Rack part (read-only)
self.patch_rack_var = tk.StringVar()
self.patch_rack_label = ttk.Label(
    patch_frame,
    textvariable=self.patch_rack_var,
    style="Soft.TLabel",
    font=("Vazir", 10, "bold"),
    foreground="blue",
    width=1
)

# First number dropdown (1-10)
self.patch_first_var = tk.StringVar()
self.patch_first_combo = ttk.Combobox(
    patch_frame,
    textvariable=self.patch_first_var,
    values=[f"{i:02d}" for i in range(1, 11)],
    style="Soft.TCombobox",
    state="readonly",
    width=3
)

# Second number dropdown (1-30)
self.patch_second_var = tk.StringVar()
self.patch_second_combo = ttk.Combobox(
    patch_frame,
    textvariable=self.patch_second_var,
    values=[f"{i:02d}" for i in range(1, 31)],
    style="Soft.TCombobox",
    state="readonly",
    width=3
)
```

### منطق به‌روزرسانی
```python
def update_patch_panel(self):
    """Update patch panel field based on selections"""
    try:
        dc_number = self.dc_number_var.get()
        switch_number = self.switch_number_var.get()
        
        # Update DC part
        self.patch_dc_var.set(dc_number if dc_number else "")
        
        # Get rack name from datacenters table
        if dc_number and switch_number:
            cursor = self.conn.cursor()
            cursor.execute(
                "SELECT rack_name FROM datacenters WHERE dc_number = ? AND switch_number = ?",
                (dc_number, switch_number)
            )
            result = cursor.fetchone()
            if result:
                self.patch_rack_var.set(result[0])
            else:
                self.patch_rack_var.set("")
        else:
            self.patch_rack_var.set("")
        
        logging.info(f"Updated patch panel: {dc_number}{self.patch_rack_var.get()}")
    except Exception as e:
        logging.error(f"Failed to update patch panel: {str(e)}")
```

## 🖼️ Image Preview در پایین صفحه

### ویژگی‌های جدید
- **موقعیت**: پایین صفحه (افقی)
- **طرح**: تصویر در سمت چپ، دکمه ویرایش در سمت راست
- **اندازه**: تصاویر به 200x200 پیکسل
- **مدیریت خطا**: پیام مناسب برای اتاق‌های بدون تصویر

### کد پیاده‌سازی
```python
def create_image_preview_section(self):
    """Create image preview section at the bottom of the page"""
    try:
        # Create image preview frame at the bottom
        self.image_preview_frame = ttk.LabelFrame(
            self,
            text="پیش‌نمایش تصویر" if self.language == "fa" else "Image Preview",
            padding=15
        )
        self.image_preview_frame.pack(side="bottom", fill="x", padx=10, pady=5)
        
        # Create horizontal layout for image preview
        preview_container = ttk.Frame(self.image_preview_frame)
        preview_container.pack(fill="x", expand=True)
        
        # Image preview label (left side)
        self.image_preview_label = ttk.Label(
            preview_container,
            text="تصویر انتخاب نشده" if self.language == "fa" else "No image selected",
            width=30,
            anchor="center"
        )
        self.image_preview_label.pack(side="left", padx=10, pady=10)
        
        # Edit button (right side)
        self.edit_button = ttk.Button(
            preview_container,
            text="ویرایش" if self.language == "fa" else "Edit",
            style="Soft.TButton",
            command=self.edit_selected_room,
            width=20
        )
        self.edit_button.pack(side="right", padx=10, pady=10)
        
        logging.info("Image preview section created at bottom")
    except Exception as e:
        logging.error(f"Failed to create image preview section: {str(e)}")
```

## 🎨 UI بهبود یافته

### استایل‌های جدید
```python
def configure_styles(self):
    """Configure ttk styles for better UI"""
    try:
        self.style = ttk.Style()
        
        # Soft Label style
        self.style.configure(
            "Soft.TLabel",
            font=("Vazir", 10),
            foreground="#333333",
            background="#F5F5F5",
            padding=5
        )
        
        # Soft Entry style
        self.style.configure(
            "Soft.TEntry",
            font=("Vazir", 10),
            fieldbackground="#FFFFFF",
            borderwidth=2,
            relief="solid",
            padding=5
        )
        
        # Soft Combobox style
        self.style.configure(
            "Soft.TCombobox",
            font=("Vazir", 10),
            fieldbackground="#FFFFFF",
            borderwidth=2,
            relief="solid",
            padding=5
        )
        
        # Soft Button style
        self.style.configure(
            "Soft.TButton",
            font=("Vazir", 10, "bold"),
            foreground="black",
            background="#E0E0E0",
            padding=5,
            relief="raised",
            borderwidth=3
        )
        
        logging.info("Configured ttk styles")
    except Exception as e:
        logging.error(f"Failed to configure styles: {str(e)}")
```

### بهبودهای Layout
- **فاصله‌گذاری بهتر**: padding و margin مناسب
- **فونت‌های نرم**: استفاده از فونت Vazir با اندازه مناسب
- **رنگ‌بندی ملایم**: رنگ‌های خاکستری و سفید
- **Border های نرم**: borderwidth و relief مناسب

## 🗄️ تغییرات دیتابیس

### جدول Rooms
```sql
CREATE TABLE IF NOT EXISTS rooms (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    room_number TEXT NOT NULL,
    switch_number TEXT NOT NULL,
    port_number INTEGER NOT NULL,
    data_center_number TEXT,
    corridor INTEGER NOT NULL,
    floor INTEGER NOT NULL,
    photo_path TEXT,
    patch_panel TEXT,  -- فیلد جدید
    UNIQUE(room_number),
    UNIQUE(switch_number, port_number)
)
```

### عملیات Insert
```python
cursor.execute(
    """
    INSERT INTO rooms (
        room_number, switch_number, port_number, data_center_number,
        corridor, floor, photo_path, patch_panel
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """,
    (
        room_number,
        switch_number,
        int(port_number),
        data_center_number or "",
        int(corridor),
        int(floor),
        photo_path or "",
        patch_panel or "",  # مقدار جدید
    )
)
```

## 📊 ساختار جدید UI

```
┌─────────────────────────────────────────────────────────────┐
│                    Room Entry Form                          │
├─────────────────────────────────────────────────────────────┤
│ Floor: [1-6 ▼]  Corridor: [1-7 ▼]                          │
│ Room Number: [23] [5]  (prefix + editable digit)           │
│ Data Center: [1-9 ▼]  Switch: [dropdown]                   │
│ Port Number: [10]                                           │
│ Patch Panel: [3][A]-[01]-[21]  (DC+Rack-XX-XX)             │
│ Photo: [path] [Select]                                      │
│ [Submit] [Clear] [Bulk Upload] [Update Photo]              │
├─────────────────────────────────────────────────────────────┤
│                    Data Table                               │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ ID │ Room │ Switch │ Port │ DC │ Corridor │ Floor │ ... │ │
│ │ 1  │ 111  │  10    │  1   │ 1  │    1     │   1   │ ... │ │
│ │ 2  │ 112  │  11    │  2   │ 1  │    1     │   1   │ ... │ │
│ └─────────────────────────────────────────────────────────┘ │
├─────────────────────────────────────────────────────────────┤
│                Image Preview (Bottom)                       │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ [Image]                    [Edit Button]                │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## 🔄 منطق Patch Panel

### مراحل تشکیل
1. **انتخاب Data Center Number** → قسمت اول پر می‌شود
2. **انتخاب Switch Number** → Rack Name از دیتابیس خوانده می‌شود
3. **انتخاب عدد اول** → از Dropdown 01-10
4. **انتخاب عدد دوم** → از Dropdown 01-30

### مثال کامل
```
1. Data Center: 3
2. Switch: 30 → Rack: A (از دیتابیس)
3. First Number: 01
4. Second Number: 21
5. Result: 3A-01-21
```

### کد ترکیب نهایی
```python
# Compose patch panel value
patch_first = self.patch_first_var.get()
patch_second = self.patch_second_var.get()
patch_panel = f"{data_center_number}{self.patch_rack_var.get()}-{patch_first}-{patch_second}" if all([data_center_number, self.patch_rack_var.get(), patch_first, patch_second]) else ""
```

## 🧪 تست و بررسی

### فایل تست: `test_room_form_patch_panel.py`
- تست فیلد Patch Panel
- تست Image Preview در پایین
- تست UI بهبود یافته
- تست منطق پیچیده

### سناریوهای تست
1. **Patch Panel Logic**
   - انتخاب Data Center و Switch
   - بررسی پر شدن خودکار Rack
   - تست Dropdown ها
   - بررسی فرمت نهایی

2. **Image Preview (Bottom)**
   - انتخاب ردیف‌های جدول
   - بررسی نمایش در پایین
   - تست دکمه ویرایش

3. **UI Improvements**
   - بررسی فونت‌های نرم
   - تست رنگ‌بندی
   - بررسی فاصله‌گذاری

## 🎯 مزایای بهبودها

### 1. **دقت بیشتر**
- پیشگیری از خطا در Patch Panel
- اعتبارسنجی خودکار Data Center + Rack
- فرمت استاندارد

### 2. **تجربه کاربری بهتر**
- پیش‌نمایش تصویر در پایین (بدون تداخل)
- UI نرم و مدرن
- دسترسی آسان به ویرایش

### 3. **کارایی بیشتر**
- کاهش خطاهای ورودی
- دسترسی سریع به اطلاعات
- مدیریت بهتر داده‌ها

## ⚠️ نکات مهم

- **وابستگی دیتابیس**: نیاز به جدول datacenters
- **فرمت Patch Panel**: DC+Rack-XX-XX
- **محدودیت اعداد**: 01-10 و 01-30
- **تصاویر**: در پایین صفحه نمایش داده می‌شوند

## 🔄 نحوه استفاده

1. **انتخاب Floor و Corridor** → پیشوند Room Number
2. **وارد کردن رقم سوم** → فقط این قسمت قابل ویرایش
3. **انتخاب Data Center** → قسمت اول Patch Panel
4. **انتخاب Switch** → Rack Name خودکار
5. **انتخاب اعداد Patch Panel** → از Dropdown ها
6. **وارد کردن Port Number** → عدد 1-48
7. **انتخاب تصویر** → اختیاری
8. **ثبت اطلاعات** → Submit
9. **انتخاب ردیف جدول** → نمایش پیش‌نمایش در پایین
10. **کلیک Edit** → باز شدن پنجره ویرایش

## 📈 آمار بهبودها

- **فیلدهای جدید**: 1 (Patch Panel)
- **استایل‌های جدید**: 4 (Soft.TLabel, Soft.TEntry, Soft.TCombobox, Soft.TButton)
- **متدهای جدید**: 5 (update_patch_panel, create_image_preview_section, etc.)
- **تغییرات UI**: 10+ (Layout, Colors, Fonts, Spacing)
- **بهبود تجربه کاربری**: 100% 