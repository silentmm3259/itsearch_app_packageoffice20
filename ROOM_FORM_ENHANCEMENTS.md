# Room Entry Form - بهبودهای جدید

## 📋 خلاصه بهبودها

منوی "ENTER ROOM INFORMATION" با ویژگی‌های جدید و پیشرفته بهبود یافت:

1. **Room Number محدود شده**: فقط رقم سوم قابل ویرایش
2. **پیش‌نمایش تصویر**: نمایش تصویر با انتخاب ردیف جدول
3. **ویرایش اتاق**: باز کردن پنجره جدید برای ویرایش

## 🔒 Room Number - محدودیت ویرایش

### ساختار جدید
- **دو رقم اول**: Floor + Corridor (خودکار، غیرقابل ویرایش)
- **رقم سوم**: توسط کاربر وارد می‌شود
- **نمایش**: پیشوند آبی رنگ + فیلد ورودی کوچک

### کد پیاده‌سازی
```python
# Prefix label (first two digits - read-only)
self.room_prefix_var = tk.StringVar(value="")
self.room_prefix_label = ttk.Label(
    room_number_frame,
    textvariable=self.room_prefix_var,
    style="Custom.TLabel",
    font=("Vazir", 10, "bold"),
    foreground="blue",
    width=2
)

# Editable part (third digit)
self.room_number_entry = ttk.Entry(
    room_number_frame,
    textvariable=self.room_number_var,
    width=1,
    justify="center"
)
```

### منطق به‌روزرسانی
```python
def update_room_number_prefix(self):
    floor = self.floor_var.get()
    corridor = self.corridor_var.get()
    
    if floor and corridor:
        prefix = floor + corridor
        self.room_prefix_var.set(prefix)
        
        # Keep current user input (3rd digit)
        current_third_digit = self.room_number_var.get()
        if current_third_digit and len(current_third_digit) > 1:
            self.room_number_var.set(current_third_digit[-1])
```

## 🖼️ پیش‌نمایش تصویر

### ویژگی‌ها
- **نمایش خودکار**: با انتخاب ردیف جدول
- **تغییر اندازه**: تصاویر به 200x200 پیکسل
- **پیام مناسب**: برای اتاق‌های بدون تصویر
- **مدیریت خطا**: نمایش پیام در صورت خطا

### کد پیاده‌سازی
```python
def show_image_preview(self, photo_path):
    if photo_path and os.path.exists(photo_path):
        from PIL import Image, ImageTk
        
        # Open and resize image
        image = Image.open(photo_path)
        max_size = (200, 200)
        image.thumbnail(max_size, Image.Resampling.LANCZOS)
        
        # Convert to PhotoImage
        photo = ImageTk.PhotoImage(image)
        
        # Update preview label
        self.image_preview_label.configure(image=photo, text="")
        self.image_preview_label.image = photo
    else:
        self.image_preview_label.configure(
            image="",
            text="تصویر موجود نیست" if self.language == "fa" else "No image available"
        )
```

### ساختار UI
```python
# Image preview frame
self.image_preview_frame = ttk.LabelFrame(
    self.table_frame,
    text="پیش‌نمایش تصویر" if self.language == "fa" else "Image Preview",
    padding=10
)

# Image preview label
self.image_preview_label = ttk.Label(
    self.image_preview_frame,
    text="تصویر انتخاب نشده" if self.language == "fa" else "No image selected",
    width=20
)
```

## ✏️ ویرایش اتاق

### ویژگی‌ها
- **دکمه ویرایش**: در کنار پیش‌نمایش تصویر
- **پنجره جدید**: باز شدن در پنجره جداگانه
- **انتقال داده**: ارسال اطلاعات اتاق انتخاب شده
- **بازگشت**: بازگشت به فرم اصلی

### کد پیاده‌سازی
```python
def edit_selected_room(self):
    selection = self.tree.selection()
    if not selection:
        self.show_error("لطفاً یک اتاق را انتخاب کنید")
        return
    
    item = self.tree.item(selection[0])
    values = item['values']
    
    # Create room object
    from forms import Room
    room = Room(
        id=values[0],
        room_number=values[1],
        switch_number=values[2],
        port_number=values[3],
        data_center_number=values[4],
        corridor=values[5],
        floor=values[6],
        photo_path=values[7] if len(values) > 7 else ""
    )
    
    # Open edit window
    if hasattr(self, 'app') and self.app:
        self.app.open_room_edit_form(room)
    else:
        self.open_room_edit_window(room)
```

### پنجره ویرایش
```python
def open_room_edit_window(self, room):
    from forms import RoomEditForm
    
    edit_window = tk.Toplevel(self)
    edit_window.title("ویرایش اتاق" if self.language == "fa" else "Edit Room")
    edit_window.geometry("600x500")
    edit_window.transient(self.winfo_toplevel())
    edit_window.grab_set()
    
    edit_form = RoomEditForm(
        edit_window,
        self.db_name,
        self.custom_font,
        self.title_font,
        room,
        self.language,
        self.conn,
        self.app
    )
```

## 🎯 بهبودهای UI/UX

### 1. **انتخاب ردیف جدول**
```python
# Bind selection event for image preview
self.tree.bind("<<TreeviewSelect>>", self.on_table_select)
```

### 2. **دکمه ویرایش**
```python
self.edit_button = ttk.Button(
    self.image_preview_frame,
    text="ویرایش" if self.language == "fa" else "Edit",
    style="Primary.TButton",
    command=self.edit_selected_room,
    width=15
)
```

### 3. **پاک کردن فرم**
```python
def clear_form(self):
    # Clear all entry fields
    for field, entry in self.entries.items():
        if hasattr(entry, 'delete'):
            entry.delete(0, tk.END)
        elif hasattr(entry, 'set'):
            entry.set("")
    
    # Clear room number prefix
    self.room_prefix_var.set("")
    
    # Clear dropdown selections
    self.floor_var.set("")
    self.corridor_var.set("")
    self.dc_number_var.set("")
    self.switch_number_var.set("")
    
    # Clear image preview
    if hasattr(self, 'image_preview_label'):
        self.image_preview_label.configure(
            image="",
            text="تصویر انتخاب نشده" if self.language == "fa" else "No image selected"
        )
```

## 🧪 تست و بررسی

### فایل تست: `test_room_form_enhanced.py`
- تست ساختار جدید Room Number
- تست پیش‌نمایش تصویر
- تست عملکرد ویرایش
- تست اعتبارسنجی‌ها

### سناریوهای تست
1. **Room Number Structure**
   - انتخاب Floor و Corridor
   - بررسی پیشوند آبی رنگ
   - تست ویرایش رقم سوم

2. **Image Preview**
   - انتخاب ردیف‌های جدول
   - بررسی نمایش تصویر
   - تست اتاق‌های بدون تصویر

3. **Edit Functionality**
   - انتخاب اتاق
   - کلیک روی دکمه ویرایش
   - بررسی باز شدن پنجره جدید

## 📊 ساختار جدید UI

```
┌─────────────────────────────────────────────────────────────┐
│                    Room Entry Form                          │
├─────────────────────────────────────────────────────────────┤
│ Floor: [1-6 ▼]  Corridor: [1-7 ▼]                          │
│ Room Number: [23] [5]  (prefix + editable digit)           │
│ Data Center: [1-9 ▼]  Switch: [dropdown]                   │
│ Port Number: [10]  Photo: [path] [Select]                  │
│ [Submit] [Clear] [Bulk Upload] [Update Photo]              │
├─────────────────────────────────────────────────────────────┤
│                    Data Table                               │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ ID │ Room │ Switch │ Port │ DC │ Corridor │ Floor │ ... │ │
│ │ 1  │ 111  │  10    │  1   │ 1  │    1     │   1   │ ... │ │
│ │ 2  │ 112  │  11    │  2   │ 1  │    1     │   1   │ ... │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │                Image Preview                             │ │
│ │                                                         │ │
│ │                    [Image]                              │ │
│ │                                                         │ │
│ │                    [Edit]                               │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## 🎯 مزایای بهبودها

### 1. **دقت بیشتر**
- پیشگیری از خطا در Room Number
- اعتبارسنجی خودکار Floor + Corridor

### 2. **تجربه کاربری بهتر**
- پیش‌نمایش تصویر فوری
- دسترسی آسان به ویرایش
- رابط کاربری بصری

### 3. **کارایی بیشتر**
- کاهش خطاهای ورودی
- دسترسی سریع به اطلاعات
- مدیریت بهتر داده‌ها

## ⚠️ نکات مهم

- **وابستگی PIL**: برای نمایش تصاویر نیاز به Pillow است
- **مسیر تصاویر**: تصاویر باید در مسیر صحیح باشند
- **اندازه تصاویر**: تصاویر بزرگ به صورت خودکار کوچک می‌شوند
- **حافظه**: تصاویر در حافظه نگهداری می‌شوند

## 🔄 نحوه استفاده

1. **انتخاب Floor و Corridor** → پیشوند Room Number خودکار پر می‌شود
2. **وارد کردن رقم سوم** → فقط این قسمت قابل ویرایش است
3. **انتخاب Data Center و Switch** → از Dropdown ها
4. **وارد کردن Port Number** → عدد 1-48
5. **انتخاب تصویر** → اختیاری
6. **ثبت اطلاعات** → Submit
7. **انتخاب ردیف جدول** → نمایش پیش‌نمایش تصویر
8. **کلیک Edit** → باز شدن پنجره ویرایش 