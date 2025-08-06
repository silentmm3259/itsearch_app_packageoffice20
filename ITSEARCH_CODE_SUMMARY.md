# خلاصه کد اصلی IT Search Application

## فایل اصلی: `itsearch.py`

### ساختار کلی
این فایل شامل کلاس اصلی `DataCenterApp` است که یک برنامه مدیریت دیتاسنتر با رابط کاربری گرافیکی است.

## بخش‌های اصلی کد

### 1. Import ها و تنظیمات اولیه
```python
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from tkinter.font import Font
from lang import get_text
from room_entry import RoomEntryForm
from forms import RoomEditForm, Room
import logging
from PIL import Image, ImageTk
import os
import sys
from datetime import datetime
from tkinter.filedialog import asksaveasfilename
from ip_range_entry import IPRangeEntryForm
from utils import setup_logging, log_error, log_user_action, log_database_operation
import traceback
```

### 2. سیستم Error Logging
```python
# Import enhanced error logging system
try:
    from error_logger import (
        log_error as enhanced_log_error, log_user_message, log_system_event, log_debug,
        MessageType, ErrorSeverity, get_error_summary
    )
    ERROR_LOGGING_ENABLED = True
except ImportError:
    ERROR_LOGGING_ENABLED = False
    def enhanced_log_error(*args, **kwargs): pass
    def log_user_message(*args, **kwargs): pass
    def log_system_event(*args, **kwargs): pass
    def log_debug(*args, **kwargs): pass
```

### 3. سیستم امنیتی
```python
# Initialize security flag
SECURITY_ENABLED = False  # Disabled for fallback authentication
print("✅ New unified authentication system loaded successfully (disabled for fallback)")
```

### 4. توابع نمایش پیام‌ها
```python
def show_error_message(title: str, message: str, parent=None, user: str = None):
    """نمایش پیام خطا با ثبت در لاگ"""
    try:
        if ERROR_LOGGING_ENABLED:
            # Use ASCII-safe logging for Windows compatibility
            safe_title = title.encode('ascii', 'ignore').decode('ascii') if title else "Error"
            safe_message = message.encode('ascii', 'ignore').decode('ascii') if message else "Unknown error"
            
            enhanced_log_error(
                title=safe_title,
                message=safe_message,
                severity=ErrorSeverity.MEDIUM,
                component="ui",
                user=user,
                context={"dialog_type": "error", "parent": str(parent) if parent else None}
            )
            log_user_message(
                title=safe_title,
                message=safe_message,
                message_type=MessageType.ERROR,
                user=user,
                user_action="error_dialog_shown"
            )
    except Exception as e:
        logging.error(f"Error in show_error_message: {e}")
    
    messagebox.showerror(title, message, parent=parent)
```

### 5. کلاس اصلی DataCenterApp

#### Constructor
```python
def __init__(self, root):
    self.root = root
    self.root.title("IT Search System")
    self.root.geometry("1366x768")
    self.root.state('zoomed')
    
    # Initialize new unified authentication system
    if SECURITY_ENABLED:
        self.auth_system = auth_system
        self.backup_system = backup_system
        logging.info("Unified authentication system initialized")
    
    # Initialize security and database systems
    self._initialize_systems()
```

#### متدهای اصلی

##### ایجاد دیتابیس
```python
def create_database(self):
    try:
        os.makedirs(os.path.dirname(self.DB_NAME), exist_ok=True)
        self.conn = sqlite3.connect(self.DB_NAME)
        cursor = self.conn.cursor()
        
        # Create tables with proper structure
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS rooms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_number TEXT NOT NULL,
                switch_number TEXT NOT NULL,
                port_number INTEGER NOT NULL,
                data_center_number TEXT,
                corridor INTEGER NOT NULL,
                floor INTEGER NOT NULL,
                photo_path TEXT,
                patch_panel TEXT,
                UNIQUE(switch_number, port_number)
            )
        """)
        
        # Add other tables...
        self.conn.commit()
        logging.info("Database created successfully with enhanced features")
        
    except sqlite3.Error as e:
        error_msg = get_text(self.language, "db_error").format(str(e))
        self.show_error(error_msg)
        logging.error(f"Database creation failed: {str(e)}")
```

##### احراز هویت
```python
def validate_login(self, username, password):
    try:
        if not SECURITY_ENABLED or not hasattr(self, 'auth_system'):
            # Fallback to simple authentication for ROOT user
            if username.upper() == "ROOT" and password == "ROOT":
                self.current_user = username
                self.current_user_role = "ROOT"
                self.show_main_frame()
                logging.info(f"User {username} logged in with fallback authentication")
                return
            else:
                show_error_message("خطا در ورود", "نام کاربری یا رمز عبور اشتباه است.", user=username)
                return
                
        # Advanced authentication logic...
        
    except Exception as e:
        error_msg = get_text(self.language, "db_error").format(str(e))
        self.show_motion_toast(error_msg)
```

##### نمایش فرم ورود
```python
def show_login_frame(self):
    try:
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Create login UI
        outer_frame = tk.Frame(self.root, bg="#F8F9FA")
        outer_frame.pack(fill="both", expand=True)
        
        # Login card
        card = tk.Frame(outer_frame, bg="white", bd=2, relief="groove")
        card.place(relx=0.5, rely=0.5, anchor="center", width=230, height=150)
        
        # Username and password fields
        tk.Label(card, text="نام کاربری:", bg="white", font=("Vazirmatn", 10)).pack(pady=5)
        username_entry = tk.Entry(card, font=("Vazirmatn", 10))
        username_entry.pack(pady=5)
        
        tk.Label(card, text="رمز عبور:", bg="white", font=("Vazirmatn", 10)).pack(pady=5)
        password_entry = tk.Entry(card, show="*", font=("Vazirmatn", 10))
        password_entry.pack(pady=5)
        
        # Login button
        login_btn = tk.Button(card, text="ورود", command=lambda: self.validate_login(
            username_entry.get(), password_entry.get()
        ), bg="#007BFF", fg="white", font=("Vazirmatn", 10))
        login_btn.pack(pady=10)
        
    except Exception as e:
        error_msg = get_text(self.language, "form_render_error").format(str(e))
        self.show_error(error_msg)
        logging.error(f"Failed to display login frame: {e}")
```

##### نمایش منوی اصلی
```python
def show_main_frame(self):
    try:
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Main menu with buttons
        main_frame = tk.Frame(self.root, bg="#F8F9FA")
        main_frame.pack(fill="both", expand=True)
        
        # Menu buttons
        buttons = [
            ("ورود اطلاعات اتاق", self.show_room_entry),
            ("مشاهده اتاق‌ها", self.show_room),
            ("ورود اطلاعات دیتاسنتر", self.show_dc_entry),
            ("رزرو IP", self.show_ip_reservation),
            ("ورود محدوده IP", self.show_ip_range_entry),
            ("خروج", self.logout)
        ]
        
        for text, command in buttons:
            btn = tk.Button(main_frame, text=text, command=command,
                          bg="#007BFF", fg="white", font=("Vazirmatn", 12),
                          width=20, height=2)
            btn.pack(pady=10)
            
    except Exception as e:
        error_msg = get_text(self.language, "form_render_error").format(str(e))
        self.show_error(error_msg)
        logging.error(f"Failed to display main frame: {e}")
```

##### جستجوی اتاق‌ها
```python
def search_rooms(self, room_number, switch_number, port_number, data_center, corridor, floor):
    try:
        query = "SELECT * FROM rooms WHERE 1=1"
        params = []
        
        if room_number:
            query += " AND room_number LIKE ?"
            params.append(f"%{room_number}%")
        
        if switch_number:
            query += " AND switch_number LIKE ?"
            params.append(f"%{switch_number}%")
        
        if port_number:
            query += " AND port_number = ?"
            params.append(port_number)
        
        if data_center:
            query += " AND data_center_number LIKE ?"
            params.append(f"%{data_center}%")
        
        if corridor:
            query += " AND corridor = ?"
            params.append(corridor)
        
        if floor:
            query += " AND floor = ?"
            params.append(floor)
        
        cursor = self.conn.cursor()
        cursor.execute(query, params)
        results = cursor.fetchall()
        
        return results
        
    except Exception as e:
        logging.error(f"Search error: {e}")
        return []
```

##### خروجی PDF
```python
def export_search_results_pdf(self):
    try:
        filename = asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")],
            title="ذخیره نتایج جستجو"
        )
        
        if filename:
            self.generate_pdf_report(filename, self.search_results)
            show_success_message("موفقیت", "فایل PDF با موفقیت ایجاد شد.")
            
    except Exception as e:
        show_error_message("خطا", f"خطا در ایجاد فایل PDF: {str(e)}")
        logging.error(f"PDF export error: {e}")
```

### 6. ویژگی‌های پیشرفته

#### Toast Notifications
```python
def show_motion_toast(self, message, toast_type="info", duration=5000):
    """نمایش toast notification با انیمیشن"""
    try:
        # Create toast window
        toast = tk.Toplevel(self.root)
        toast.overrideredirect(True)
        toast.attributes('-topmost', True)
        
        # Position and style
        toast.geometry("300x60+{}+{}".format(
            self.root.winfo_x() + self.root.winfo_width() - 320,
            self.root.winfo_y() + 20
        ))
        
        # Content
        label = tk.Label(toast, text=message, 
                        bg="#333", fg="white", 
                        font=("Vazirmatn", 10),
                        wraplength=280)
        label.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Animation
        def animate_in(step=0):
            if step <= 10:
                alpha = step / 10
                toast.attributes('-alpha', alpha)
                toast.after(50, lambda: animate_in(step + 1))
            else:
                toast.after(duration, animate_out)
        
        def animate_out(step=0):
            if step <= 10:
                alpha = 1 - (step / 10)
                toast.attributes('-alpha', alpha)
                toast.after(50, lambda: animate_out(step + 1))
            else:
                toast.destroy()
        
        animate_in()
        
    except Exception as e:
        logging.error(f"Toast error: {e}")
```

#### UI Adjuster (برای کاربر ROOT)
```python
def show_ui_adjuster(self):
    """نمایش ابزار تنظیم UI (فقط برای ROOT)"""
    if self.current_user_role != "ROOT":
        self.show_permission_warning()
        return
    
    try:
        self.create_ui_adjustment_panel()
    except Exception as e:
        show_error_message("خطا", f"خطا در نمایش تنظیمات UI: {str(e)}")
        logging.error(f"UI adjuster error: {e}")
```

### 7. مدیریت خطا و Logging

#### Global Exception Handler
```python
def global_exception_handler(exc_type, exc_value, exc_traceback):
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return
    
    tb_str = ''.join(traceback.format_exception(exc_type, exc_value, exc_traceback))
    log_error(
        logging.getLogger('errors'),
        "uncaught_exception",
        f"Uncaught exception: {exc_value}",
        {
            "exception_type": str(exc_type),
            "traceback": tb_str
        }
    )
    print("خطای بحرانی رخ داد. لطفاً فایل LOG/errors.log را بررسی کنید.")
```

### 8. ویژگی‌های کلیدی

1. **مدیریت دیتابیس SQLite** - ذخیره و بازیابی اطلاعات اتاق‌ها و دیتاسنتر
2. **رابط کاربری گرافیکی** - با استفاده از Tkinter
3. **پشتیبانی از زبان فارسی** - فونت Vazirmatn و متن‌های فارسی
4. **سیستم احراز هویت** - با fallback برای کاربر ROOT
5. **جستجو و فیلتر** - جستجوی پیشرفته در اتاق‌ها
6. **خروجی PDF** - تولید گزارش‌های PDF
7. **Toast Notifications** - پیام‌های موقت با انیمیشن
8. **Logging پیشرفته** - ثبت تمام فعالیت‌ها و خطاها
9. **UI Adjuster** - تنظیم رابط کاربری (برای ROOT)
10. **مدیریت تصاویر** - آپلود و نمایش تصاویر اتاق‌ها

### 9. ساختار فایل‌ها

```
itsearch.py
├── Imports و تنظیمات
├── Error Logging System
├── Security System
├── Message Display Functions
├── DataCenterApp Class
│   ├── __init__()
│   ├── create_database()
│   ├── validate_login()
│   ├── show_login_frame()
│   ├── show_main_frame()
│   ├── search_rooms()
│   ├── show_room_entry()
│   ├── show_room()
│   ├── export_search_results_pdf()
│   ├── show_motion_toast()
│   └── UI Adjuster Methods
└── Global Exception Handler
```

### 10. نکات مهم

- **Encoding**: پشتیبانی از UTF-8 برای کاراکترهای فارسی
- **Error Handling**: مدیریت کامل خطاها با logging
- **Security**: سیستم احراز هویت با fallback
- **UI/UX**: رابط کاربری مدرن با انیمیشن‌ها
- **Database**: استفاده از SQLite با ساختار بهینه
- **Logging**: سیستم logging پیشرفته برای debugging

این کد یک برنامه کامل مدیریت دیتاسنتر است که قابلیت‌های مختلفی از جمله ورود اطلاعات، جستجو، گزارش‌گیری و مدیریت کاربران را فراهم می‌کند. 