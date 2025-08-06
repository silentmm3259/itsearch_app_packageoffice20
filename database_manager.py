import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
import logging
from typing import Dict, List, Tuple
import hashlib
import secrets
from datetime import datetime
from lang import get_text

class DatabaseManager:
    """مدیریت دیتابیس برای کاربر ROOT - حذف امن داده‌ها"""
    
    def __init__(self, db_path: str, language: str = "en"):
        self.db_path = db_path
        self.language = language
        self.logger = logging.getLogger('database_manager')
        
        # تعریف انواع داده‌ها و جداول مربوطه
        self.data_types = {
            "HQ": {
                "table": "hq_info",
                "description_key": "hq_data_description",
                "dependent_tables": []
            },
            "ROOM": {
                "table": "rooms", 
                "description_key": "room_data_description",
                "dependent_tables": []
            },
            "IP": {
                "table": "ip_reservations",
                "description_key": "ip_data_description",
                "dependent_tables": ["ip_ranges"]
            },
            "IP_RANGES": {
                "table": "ip_ranges",
                "description_key": "ip_ranges_data_description",
                "dependent_tables": []
            },
            "DATACENTER": {
                "table": "datacenters",
                "description_key": "datacenter_data_description",
                "dependent_tables": []
            },
            "USERS": {
                "table": "secure_users",
                "description_key": "users_data_description",
                "dependent_tables": ["user_sessions", "login_attempts"],
                "exclude_condition": "username != 'ROOT'"
            },
            "SESSIONS": {
                "table": "user_sessions",
                "description_key": "sessions_data_description",
                "dependent_tables": []
            },
            "LOGIN_ATTEMPTS": {
                "table": "login_attempts", 
                "description_key": "login_attempts_data_description",
                "dependent_tables": []
            },
            "SECURITY_LOGS": {
                "table": "security_logs",
                "description_key": "security_logs_data_description",
                "dependent_tables": []
            },
            "RESERVED_IPS": {
                "table": "reserved_ips",
                "description_key": "reserved_ips_data_description",
                "dependent_tables": []
            }
        }
    
    def verify_root_password(self, password: str) -> bool:
        """تأیید رمز عبور کاربر ROOT"""
        try:
            # ابتدا از سیستم احراز هویت پیشرفته استفاده کن
            try:
                from enhanced_user_manager import EnhancedUserManager
                user_manager = EnhancedUserManager(self.db_path)
                user = user_manager.authenticate_user("ROOT", password)
                if user and user.role.value == "ROOT":
                    return True
            except Exception as e:
                self.logger.warning(f"Enhanced auth failed, trying legacy: {e}")
            
            # اگر سیستم پیشرفته کار نکرد، از سیستم قدیمی استفاده کن
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute("SELECT password_hash, salt FROM secure_users WHERE username = 'ROOT'")
            result = cursor.fetchone()
            conn.close()
            
            if not result:
                return False
                
            stored_hash, salt = result
            computed_hash, _ = self._hash_password(password, salt)
            
            return secrets.compare_digest(computed_hash, stored_hash)
            
        except Exception as e:
            self.logger.error(f"Error verifying ROOT password: {e}")
            return False
    
    def _hash_password(self, password: str, salt: str) -> Tuple[str, str]:
        """هش کردن رمز عبور"""
        hash_obj = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            100000
        )
        password_hash = hash_obj.hex()
        return password_hash, salt
    
    def get_data_count(self, data_type: str) -> int:
        """دریافت تعداد رکوردهای یک نوع داده"""
        try:
            if data_type not in self.data_types:
                return 0
                
            table_info = self.data_types[data_type]
            table_name = table_info["table"]
            exclude_condition = table_info.get("exclude_condition", "")
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if exclude_condition:
                query = f"SELECT COUNT(*) FROM {table_name} WHERE {exclude_condition}"
            else:
                query = f"SELECT COUNT(*) FROM {table_name}"
                
            cursor.execute(query)
            count = cursor.fetchone()[0]
            conn.close()
            
            return count
            
        except Exception as e:
            self.logger.error(f"Error getting count for {data_type}: {e}")
            return 0
    
    def delete_data(self, data_type: str) -> Tuple[bool, str]:
        """حذف داده‌های یک نوع خاص"""
        try:
            if data_type not in self.data_types:
                return False, get_text(self.language, "delete_error").format(f"Invalid data type: {data_type}")
            
            table_info = self.data_types[data_type]
            table_name = table_info["table"]
            exclude_condition = table_info.get("exclude_condition", "")
            description = get_text(self.language, table_info["description_key"])
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # حذف داده‌های وابسته اول
            for dependent_table in table_info["dependent_tables"]:
                try:
                    cursor.execute(f"DELETE FROM {dependent_table}")
                    self.logger.info(f"Deleted from dependent table: {dependent_table}")
                except Exception as e:
                    self.logger.warning(f"Could not delete from dependent table {dependent_table}: {e}")
            
            # حذف داده‌های اصلی
            if exclude_condition:
                query = f"DELETE FROM {table_name} WHERE {exclude_condition}"
            else:
                query = f"DELETE FROM {table_name}"
            
            cursor.execute(query)
            deleted_count = cursor.rowcount
            
            conn.commit()
            conn.close()
            
            self.logger.info(f"Successfully deleted {deleted_count} records from {table_name}")
            return True, get_text(self.language, "delete_success").format(deleted_count, description)
            
        except Exception as e:
            self.logger.error(f"Error deleting data for {data_type}: {e}")
            return False, get_text(self.language, "delete_error").format(str(e))
    
    def get_all_data_counts(self) -> Dict[str, int]:
        """دریافت تعداد همه انواع داده‌ها"""
        counts = {}
        for data_type in self.data_types.keys():
            counts[data_type] = self.get_data_count(data_type)
        return counts


class RootDeleteDialog:
    """دیالوگ حذف داده‌ها برای کاربر ROOT"""
    
    def __init__(self, parent, db_manager: DatabaseManager, language: str = "en"):
        self.parent = parent
        self.db_manager = db_manager
        self.language = language
        self.result = None
        
        # ایجاد پنجره دیالوگ
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(get_text(language, "root_database_manager") + " - ROOT")
        self.dialog.geometry("600x500")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # مرکز قرار دادن دیالوگ
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (600 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (500 // 2)
        self.dialog.geometry(f"600x500+{x}+{y}")
        
        self.create_widgets()
        self.load_data_counts()
    
    def create_widgets(self):
        """ایجاد ویجت‌های دیالوگ"""
        # عنوان
        title_label = tk.Label(
            self.dialog,
            text="🗑️ " + get_text(self.language, "root_database_manager"),
            font=("Segoe UI", 16, "bold"),
            fg="#D32F2F"
        )
        title_label.pack(pady=(20, 10))
        
        # توضیحات
        desc_label = tk.Label(
            self.dialog,
            text="⚠️ " + get_text(self.language, "database_delete_warning"),
            font=("Segoe UI", 10),
            fg="#FF5722",
            wraplength=550
        )
        desc_label.pack(pady=(0, 20))
        
        # فریم اصلی
        main_frame = ttk.Frame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # لیست انواع داده‌ها
        list_frame = ttk.LabelFrame(main_frame, text=get_text(self.language, "select_data_type"), padding=10)
        list_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        # Treeview برای نمایش انواع داده‌ها
        columns = ("نوع", "توضیحات", "تعداد")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=8)
        
        # تنظیم ستون‌ها
        self.tree.heading("نوع", text=get_text(self.language, "data_type"))
        self.tree.heading("توضیحات", text=get_text(self.language, "description"))
        self.tree.heading("تعداد", text=get_text(self.language, "record_count"))
        
        self.tree.column("نوع", width=120)
        self.tree.column("توضیحات", width=250)
        self.tree.column("تعداد", width=80, anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # فریم دکمه‌ها
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x", pady=(10, 0))
        
        # دکمه حذف با استایل سفارشی
        self.delete_button = tk.Button(
            button_frame,
            text="🗑️ " + get_text(self.language, "delete_selected_data"),
            command=self.delete_selected_data,
            font=("Segoe UI", 10, "bold"),
            bg="#D32F2F",  # قرمز تیره
            fg="white",    # متن سفید
            activebackground="#B71C1C",  # قرمز تیره‌تر هنگام کلیک
            activeforeground="white",
            relief="raised",
            bd=2,
            padx=15,
            pady=5,
            cursor="hand2"
        )
        self.delete_button.pack(side="left", padx=(0, 10))
        
        # دکمه بستن
        close_button = tk.Button(
            button_frame,
            text="❌ " + get_text(self.language, "close"),
            command=self.dialog.destroy,
            font=("Segoe UI", 10),
            bg="#757575",  # خاکستری
            fg="white",
            activebackground="#616161",
            activeforeground="white",
            relief="raised",
            bd=2,
            padx=15,
            pady=5,
            cursor="hand2"
        )
        close_button.pack(side="right")
        
        # دکمه به‌روزرسانی
        refresh_button = tk.Button(
            button_frame,
            text="🔄 " + get_text(self.language, "refresh"),
            command=self.load_data_counts,
            font=("Segoe UI", 10),
            bg="#2196F3",  # آبی
            fg="white",
            activebackground="#1976D2",
            activeforeground="white",
            relief="raised",
            bd=2,
            padx=15,
            pady=5,
            cursor="hand2"
        )
        refresh_button.pack(side="right", padx=(0, 10))
        
        # انتخاب آیتم در treeview
        self.tree.bind("<Double-1>", self.on_item_double_click)
    
    def load_data_counts(self):
        """بارگذاری تعداد رکوردها"""
        # پاک کردن treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # دریافت تعداد رکوردها
        counts = self.db_manager.get_all_data_counts()
        
        # اضافه کردن آیتم‌ها
        for data_type, table_info in self.db_manager.data_types.items():
            count = counts.get(data_type, 0)
            description = get_text(self.language, table_info["description_key"])
            self.tree.insert("", "end", values=(
                data_type,
                description,
                f"{count:,}" if count > 0 else "0"
            ))
    
    def on_item_double_click(self, event):
        """رویداد دابل کلیک روی آیتم"""
        selection = self.tree.selection()
        if selection:
            self.delete_selected_data()
    
    def delete_selected_data(self):
        """حذف داده‌های انتخاب شده"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning(get_text(self.language, "error"), get_text(self.language, "select_data_type_warning"))
            return
        
        # دریافت نوع داده انتخاب شده
        item = self.tree.item(selection[0])
        data_type = item['values'][0]
        description = item['values'][1]
        count = item['values'][2]
        
        if count == "0":
            messagebox.showinfo(get_text(self.language, "success"), get_text(self.language, "no_data_exists").format(description))
            return
        
        # نمایش پیغام تأیید
        confirm_msg = get_text(self.language, "confirm_delete_message").format(description, count, data_type)
        
        if not messagebox.askyesno(get_text(self.language, "confirm_delete_title"), confirm_msg):
            return
        
        # دریافت رمز عبور ROOT
        password = self.get_root_password()
        if not password:
            return
        
        # تأیید رمز عبور
        if not self.db_manager.verify_root_password(password):
            messagebox.showerror(get_text(self.language, "error"), get_text(self.language, "wrong_root_password"))
            return
        
        # حذف داده‌ها
        success, message = self.db_manager.delete_data(data_type)
        
        if success:
            messagebox.showinfo(get_text(self.language, "success"), message)
            self.load_data_counts()  # به‌روزرسانی لیست
        else:
            messagebox.showerror(get_text(self.language, "error"), message)
    
    def get_root_password(self):
        """دریافت رمز عبور ROOT"""
        password_dialog = tk.Toplevel(self.dialog)
        password_dialog.title(get_text(self.language, "confirm_delete_title"))
        password_dialog.geometry("400x200")
        password_dialog.resizable(False, False)
        password_dialog.transient(self.dialog)
        password_dialog.grab_set()
        
        # مرکز قرار دادن
        password_dialog.update_idletasks()
        x = (password_dialog.winfo_screenwidth() // 2) - (400 // 2)
        y = (password_dialog.winfo_screenheight() // 2) - (200 // 2)
        password_dialog.geometry(f"400x200+{x}+{y}")
        
        # محتوای دیالوگ
        tk.Label(
            password_dialog,
            text="🔐 " + get_text(self.language, "enter_root_password"),
            font=("Segoe UI", 10, "bold"),
            wraplength=350
        ).pack(pady=(20, 10))
        
        password_var = tk.StringVar()
        password_entry = tk.Entry(
            password_dialog,
            show="*",
            font=("Segoe UI", 12),
            textvariable=password_var
        )
        password_entry.pack(pady=(0, 20), padx=20, fill="x")
        password_entry.focus()
        
        result = [None]  # برای نگهداری نتیجه
        
        def on_ok():
            result[0] = password_var.get()
            password_dialog.destroy()
        
        def on_cancel():
            password_dialog.destroy()
        
        # دکمه‌ها
        button_frame = ttk.Frame(password_dialog)
        button_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        # دکمه تأیید
        confirm_btn = tk.Button(
            button_frame, 
            text=get_text(self.language, "confirm"), 
            command=on_ok,
            font=("Segoe UI", 10, "bold"),
            bg="#4CAF50",  # سبز
            fg="white",
            activebackground="#388E3C",
            activeforeground="white",
            relief="raised",
            bd=2,
            padx=15,
            pady=5,
            cursor="hand2"
        )
        confirm_btn.pack(side="left", padx=(0, 10))
        
        # دکمه انصراف
        cancel_btn = tk.Button(
            button_frame, 
            text=get_text(self.language, "cancel"), 
            command=on_cancel,
            font=("Segoe UI", 10),
            bg="#F44336",  # قرمز
            fg="white",
            activebackground="#D32F2F",
            activeforeground="white",
            relief="raised",
            bd=2,
            padx=15,
            pady=5,
            cursor="hand2"
        )
        cancel_btn.pack(side="right")
        
        # Enter key
        password_entry.bind("<Return>", lambda e: on_ok())
        
        # انتظار برای بسته شدن دیالوگ
        password_dialog.wait_window()
        
        return result[0]


def show_root_delete_dialog(parent, db_path: str, language: str = "en"):
    """نمایش دیالوگ حذف داده‌ها برای کاربر ROOT"""
    db_manager = DatabaseManager(db_path, language)
    dialog = RootDeleteDialog(parent, db_manager, language)
    return dialog 