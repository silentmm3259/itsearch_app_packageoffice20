import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import logging
from typing import Dict, List, Tuple, Optional
import hashlib
import secrets
import json
import os
import shutil
import zipfile
from datetime import datetime
from lang import get_text
import tempfile

class BackupManager:
    """مدیریت پشتیبان‌گیری امن برای کاربر ROOT"""
    
    def __init__(self, db_path: str, language: str = "en"):
        self.db_path = db_path
        self.language = language
        self.logger = logging.getLogger('backup_manager')
        
        # تعریف بخش‌های مختلف دیتابیس
        self.database_sections = {
            "HQ": {
                "tables": ["hq_info"],
                "description_key": "hq_data_description",
                "icon": "🏢"
            },
            "ROOM": {
                "tables": ["rooms"],
                "description_key": "room_data_description", 
                "icon": "🏠"
            },
            "IP": {
                "tables": ["ip_reservations", "ip_ranges"],
                "description_key": "ip_data_description",
                "icon": "🌐"
            },
            "DATACENTER": {
                "tables": ["datacenters"],
                "description_key": "datacenter_data_description",
                "icon": "🏢"
            },
            "USERS": {
                "tables": ["secure_users", "user_sessions", "login_attempts"],
                "description_key": "users_data_description",
                "icon": "👥"
            },
            "SECURITY": {
                "tables": ["security_logs", "reserved_ips"],
                "description_key": "security_logs_data_description",
                "icon": "🔒"
            },
            "FULL_DATABASE": {
                "tables": ["*"],  # همه جداول
                "description_key": "full_database_backup",
                "icon": "💾"
            }
        }
    
    def verify_root_password(self, password: str) -> bool:
        """تأیید رمز عبور کاربر ROOT"""
        try:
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
    
    def _encrypt_data(self, data: bytes, password: str) -> Tuple[bytes, str]:
        """رمزگذاری داده‌ها"""
        salt = secrets.token_hex(16)
        key = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
        
        # رمزگذاری ساده با XOR (برای نمونه - در تولید واقعی از AES استفاده کنید)
        encrypted_data = bytearray()
        for i, byte in enumerate(data):
            key_byte = key[i % len(key)]
            encrypted_byte = byte ^ key_byte
            encrypted_data.append(encrypted_byte)
        
        return bytes(encrypted_data), salt
    
    def _decrypt_data(self, encrypted_data: bytes, password: str, salt: str) -> bytes:
        """رمزگشایی داده‌ها"""
        key = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
        
        decrypted_data = bytearray()
        for i, byte in enumerate(encrypted_data):
            key_byte = key[i % len(key)]
            decrypted_byte = byte ^ key_byte
            decrypted_data.append(decrypted_byte)
        
        return bytes(decrypted_data)
    
    def get_section_data_count(self, section_name: str) -> int:
        """دریافت تعداد رکوردهای یک بخش"""
        try:
            if section_name not in self.database_sections:
                return 0
            
            section_info = self.database_sections[section_name]
            tables = section_info["tables"]
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            total_count = 0
            if tables == ["*"]:
                # همه جداول
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
                all_tables = [row[0] for row in cursor.fetchall()]
                for table in all_tables:
                    cursor.execute(f"SELECT COUNT(*) FROM {table}")
                    count = cursor.fetchone()[0]
                    total_count += count
            else:
                # جداول خاص
                for table in tables:
                    try:
                        cursor.execute(f"SELECT COUNT(*) FROM {table}")
                        count = cursor.fetchone()[0]
                        total_count += count
                    except Exception as e:
                        self.logger.warning(f"Could not count table {table}: {e}")
            
            conn.close()
            return total_count
            
        except Exception as e:
            self.logger.error(f"Error getting count for {section_name}: {e}")
            return 0
    
    def create_backup(self, section_name: str, backup_path: str, password: str) -> Tuple[bool, str]:
        """ایجاد پشتیبان از یک بخش"""
        try:
            if section_name not in self.database_sections:
                return False, get_text(self.language, "backup_error").format(f"Invalid section: {section_name}")
            
            section_info = self.database_sections[section_name]
            tables = section_info["tables"]
            
            # ایجاد دیتابیس موقت
            temp_db_path = tempfile.mktemp(suffix='.db')
            
            conn_source = sqlite3.connect(self.db_path)
            conn_backup = sqlite3.connect(temp_db_path)
            
            if tables == ["*"]:
                # پشتیبان از کل دیتابیس
                conn_source.backup(conn_backup)
            else:
                # پشتیبان از جداول خاص
                for table in tables:
                    try:
                        # کپی ساختار جدول
                        cursor = conn_source.cursor()
                        cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table}'")
                        create_sql = cursor.fetchone()
                        if create_sql:
                            conn_backup.execute(create_sql[0])
                        
                        # کپی داده‌ها
                        cursor.execute(f"SELECT * FROM {table}")
                        rows = cursor.fetchall()
                        
                        if rows:
                            # دریافت نام ستون‌ها
                            cursor.execute(f"PRAGMA table_info({table})")
                            columns = [col[1] for col in cursor.fetchall()]
                            placeholders = ','.join(['?' for _ in columns])
                            
                            insert_sql = f"INSERT INTO {table} ({','.join(columns)}) VALUES ({placeholders})"
                            conn_backup.executemany(insert_sql, rows)
                        
                        conn_backup.commit()
                        
                    except Exception as e:
                        self.logger.warning(f"Could not backup table {table}: {e}")
            
            conn_source.close()
            conn_backup.close()
            
            # خواندن فایل پشتیبان
            with open(temp_db_path, 'rb') as f:
                backup_data = f.read()
            
            # رمزگذاری داده‌ها
            encrypted_data, salt = self._encrypt_data(backup_data, password)
            
            # ایجاد فایل پشتیبان نهایی
            backup_info = {
                "section": section_name,
                "timestamp": datetime.now().isoformat(),
                "salt": salt,
                "encrypted": True,
                "version": "1.0"
            }
            
            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                zipf.writestr('backup_info.json', json.dumps(backup_info, indent=2))
                zipf.writestr('data.enc', encrypted_data)
            
            # حذف فایل موقت
            os.unlink(temp_db_path)
            
            self.logger.info(f"Successfully created backup for {section_name}")
            return True, get_text(self.language, "backup_success").format(section_name)
            
        except Exception as e:
            self.logger.error(f"Error creating backup for {section_name}: {e}")
            return False, get_text(self.language, "backup_error").format(str(e))
    
    def restore_backup(self, backup_path: str, password: str) -> Tuple[bool, str]:
        """بازگردانی پشتیبان"""
        try:
            # خواندن فایل پشتیبان
            with zipfile.ZipFile(backup_path, 'r') as zipf:
                backup_info = json.loads(zipf.read('backup_info.json').decode('utf-8'))
                encrypted_data = zipf.read('data.enc')
            
            # بررسی نسخه
            if backup_info.get("version") != "1.0":
                return False, get_text(self.language, "backup_version_error")
            
            # رمزگشایی داده‌ها
            salt = backup_info["salt"]
            decrypted_data = self._decrypt_data(encrypted_data, password, salt)
            
            # ایجاد دیتابیس موقت
            temp_db_path = tempfile.mktemp(suffix='.db')
            with open(temp_db_path, 'wb') as f:
                f.write(decrypted_data)
            
            # بازگردانی به دیتابیس اصلی
            conn_source = sqlite3.connect(temp_db_path)
            conn_target = sqlite3.connect(self.db_path)
            
            # پشتیبان از دیتابیس فعلی قبل از بازگردانی
            backup_before_restore = tempfile.mktemp(suffix='.db')
            backup_conn = sqlite3.connect(backup_before_restore)
            conn_target.backup(backup_conn)
            backup_conn.close()
            
            # بازگردانی داده‌ها
            conn_source.backup(conn_target)
            
            conn_source.close()
            conn_target.close()
            
            # حذف فایل‌های موقت
            try:
                os.unlink(temp_db_path)
                os.unlink(backup_before_restore)
            except:
                pass
            
            section_name = backup_info["section"]
            self.logger.info(f"Successfully restored backup for {section_name}")
            return True, get_text(self.language, "restore_success").format(section_name)
            
        except Exception as e:
            self.logger.error(f"Error restoring backup: {e}")
            return False, get_text(self.language, "restore_error").format(str(e))
    
    def get_all_section_counts(self) -> Dict[str, int]:
        """دریافت تعداد رکوردهای همه بخش‌ها"""
        counts = {}
        for section_name in self.database_sections.keys():
            counts[section_name] = self.get_section_data_count(section_name)
        return counts


class BackupDialog:
    """دیالوگ مدیریت پشتیبان‌گیری"""
    
    def __init__(self, parent, backup_manager: BackupManager, language: str = "en"):
        self.parent = parent
        self.backup_manager = backup_manager
        self.language = language
        
        # ایجاد پنجره دیالوگ
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(get_text(language, "backup_manager_title") + " - ROOT")
        self.dialog.geometry("700x600")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # مرکز قرار دادن دیالوگ
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (700 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (600 // 2)
        self.dialog.geometry(f"700x600+{x}+{y}")
        
        self.create_widgets()
        self.load_section_counts()
    
    def create_widgets(self):
        """ایجاد ویجت‌های دیالوگ"""
        # عنوان
        title_label = tk.Label(
            self.dialog,
            text="💾 " + get_text(self.language, "backup_manager_title"),
            font=("Segoe UI", 16, "bold"),
            fg="#1976D2"
        )
        title_label.pack(pady=(20, 10))
        
        # توضیحات
        desc_label = tk.Label(
            self.dialog,
            text="🔐 " + get_text(self.language, "backup_security_warning"),
            font=("Segoe UI", 10),
            fg="#FF5722",
            wraplength=650
        )
        desc_label.pack(pady=(0, 20))
        
        # فریم اصلی
        main_frame = ttk.Frame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # لیست بخش‌ها
        list_frame = ttk.LabelFrame(main_frame, text=get_text(self.language, "select_backup_section"), padding=10)
        list_frame.pack(fill="both", expand=True, pady=(0, 10))
        
        # Treeview برای نمایش بخش‌ها
        columns = ("بخش", "توضیحات", "تعداد")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=8)
        
        # تنظیم ستون‌ها
        self.tree.heading("بخش", text=get_text(self.language, "section"))
        self.tree.heading("توضیحات", text=get_text(self.language, "description"))
        self.tree.heading("تعداد", text=get_text(self.language, "record_count"))
        
        self.tree.column("بخش", width=120)
        self.tree.column("توضیحات", width=300)
        self.tree.column("تعداد", width=80, anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # فریم دکمه‌ها
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x", pady=(10, 0))
        
        # دکمه ایجاد پشتیبان
        self.backup_button = tk.Button(
            button_frame,
            text="💾 " + get_text(self.language, "create_backup"),
            command=self.create_backup,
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
        self.backup_button.pack(side="left", padx=(0, 10))
        
        # دکمه بازگردانی
        self.restore_button = tk.Button(
            button_frame,
            text="🔄 " + get_text(self.language, "restore_backup"),
            command=self.restore_backup,
            font=("Segoe UI", 10, "bold"),
            bg="#FF9800",  # نارنجی
            fg="white",
            activebackground="#F57C00",
            activeforeground="white",
            relief="raised",
            bd=2,
            padx=15,
            pady=5,
            cursor="hand2"
        )
        self.restore_button.pack(side="left", padx=(0, 10))
        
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
            command=self.load_section_counts,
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
    
    def load_section_counts(self):
        """بارگذاری تعداد رکوردها"""
        # پاک کردن treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # دریافت تعداد رکوردها
        counts = self.backup_manager.get_all_section_counts()
        
        # اضافه کردن آیتم‌ها
        for section_name, section_info in self.backup_manager.database_sections.items():
            count = counts.get(section_name, 0)
            description = get_text(self.language, section_info["description_key"])
            icon = section_info["icon"]
            
            self.tree.insert("", "end", values=(
                f"{icon} {section_name}",
                description,
                f"{count:,}" if count > 0 else "0"
            ))
    
    def on_item_double_click(self, event):
        """رویداد دابل کلیک روی آیتم"""
        selection = self.tree.selection()
        if selection:
            self.create_backup()
    
    def create_backup(self):
        """ایجاد پشتیبان"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning(get_text(self.language, "error"), get_text(self.language, "select_section_warning"))
            return
        
        # دریافت بخش انتخاب شده
        item = self.tree.item(selection[0])
        section_display = item['values'][0]
        section_name = section_display.split(' ', 1)[1]  # حذف آیکون
        
        # انتخاب مسیر ذخیره
        backup_path = filedialog.asksaveasfilename(
            defaultextension=".backup",
            filetypes=[(get_text(self.language, "backup_files"), "*.backup")],
            title=get_text(self.language, "save_backup_title")
        )
        
        if not backup_path:
            return
        
        # دریافت رمز عبور ROOT
        password = self.get_root_password()
        if not password:
            return
        
        # تأیید رمز عبور
        if not self.backup_manager.verify_root_password(password):
            messagebox.showerror(get_text(self.language, "error"), get_text(self.language, "wrong_root_password"))
            return
        
        # ایجاد پشتیبان
        success, message = self.backup_manager.create_backup(section_name, backup_path, password)
        
        if success:
            messagebox.showinfo(get_text(self.language, "success"), message)
        else:
            messagebox.showerror(get_text(self.language, "error"), message)
    
    def restore_backup(self):
        """بازگردانی پشتیبان"""
        # انتخاب فایل پشتیبان
        backup_path = filedialog.askopenfilename(
            filetypes=[(get_text(self.language, "backup_files"), "*.backup")],
            title=get_text(self.language, "open_backup_title")
        )
        
        if not backup_path:
            return
        
        # دریافت رمز عبور ROOT
        password = self.get_root_password()
        if not password:
            return
        
        # تأیید رمز عبور
        if not self.backup_manager.verify_root_password(password):
            messagebox.showerror(get_text(self.language, "error"), get_text(self.language, "wrong_root_password"))
            return
        
        # نمایش پیغام تأیید
        confirm_msg = get_text(self.language, "restore_confirm_message")
        if not messagebox.askyesno(get_text(self.language, "restore_confirm_title"), confirm_msg):
            return
        
        # بازگردانی پشتیبان
        success, message = self.backup_manager.restore_backup(backup_path, password)
        
        if success:
            messagebox.showinfo(get_text(self.language, "success"), message)
        else:
            messagebox.showerror(get_text(self.language, "error"), message)
    
    def get_root_password(self):
        """دریافت رمز عبور ROOT"""
        password_dialog = tk.Toplevel(self.dialog)
        password_dialog.title(get_text(self.language, "enter_root_password_title"))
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
            text="🔐 " + get_text(self.language, "enter_root_password_backup"),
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


def show_backup_dialog(parent, db_path: str, language: str = "en"):
    """نمایش دیالوگ مدیریت پشتیبان‌گیری"""
    backup_manager = BackupManager(db_path, language)
    dialog = BackupDialog(parent, backup_manager, language)
    return dialog 