#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Enhanced Database Backup and Restore System

سیستم پیشرفته پشتیبان‌گیری و بازگردانی دیتابیس
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import os
import shutil
import logging
from datetime import datetime
from typing import List, Tuple, Optional, Dict, Any
import json

class EnhancedBackupManager:
    """مدیریت پیشرفته پشتیبان‌گیری"""
    
    def __init__(self, db_path: str, backup_dir: str = "backups"):
        self.db_path = db_path
        self.backup_dir = backup_dir
        self.logger = logging.getLogger("enhanced_backup_manager")
        
        # ایجاد پوشه پشتیبان‌گیری
        os.makedirs(self.backup_dir, exist_ok=True)
        
        # فایل تنظیمات پشتیبان‌گیری
        self.config_file = os.path.join(self.backup_dir, "backup_config.json")
        self.load_config()
    
    def load_config(self):
        """بارگذاری تنظیمات"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.config = json.load(f)
            else:
                self.config = {
                    "auto_backup": True,
                    "backup_interval_hours": 24,
                    "max_backups": 10,
                    "backup_compression": False,
                    "last_backup": None
                }
                self.save_config()
        except Exception as e:
            self.logger.error(f"Error loading config: {e}")
            self.config = {}
    
    def save_config(self):
        """ذخیره تنظیمات"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)
        except Exception as e:
            self.logger.error(f"Error saving config: {e}")
    
    def create_backup(self, description: str = "", user: str = "system") -> Tuple[bool, str]:
        """ایجاد پشتیبان‌گیری"""
        try:
            # بررسی وجود فایل دیتابیس
            if not os.path.exists(self.db_path):
                return False, "فایل دیتابیس یافت نشد"
            
            # نام فایل پشتیبان
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_filename = f"backup_{timestamp}.db"
            backup_path = os.path.join(self.backup_dir, backup_filename)
            
            # کپی فایل دیتابیس
            shutil.copy2(self.db_path, backup_path)
            
            # ایجاد فایل متا
            meta_filename = f"backup_{timestamp}.meta"
            meta_path = os.path.join(self.backup_dir, meta_filename)
            
            meta_data = {
                "filename": backup_filename,
                "created_at": datetime.now().isoformat(),
                "created_by": user,
                "description": description,
                "original_size": os.path.getsize(self.db_path),
                "backup_size": os.path.getsize(backup_path),
                "tables": self.get_database_tables()
            }
            
            with open(meta_path, 'w', encoding='utf-8') as f:
                json.dump(meta_data, f, indent=2, ensure_ascii=False)
            
            # به‌روزرسانی تنظیمات
            self.config["last_backup"] = datetime.now().isoformat()
            self.save_config()
            
            # پاکسازی پشتیبان‌های قدیمی
            self.cleanup_old_backups()
            
            self.logger.info(f"Backup created: {backup_filename} by {user}")
            return True, f"پشتیبان‌گیری با موفقیت ایجاد شد: {backup_filename}"
            
        except Exception as e:
            self.logger.error(f"Error creating backup: {e}")
            return False, f"خطا در ایجاد پشتیبان‌گیری: {str(e)}"
    
    def get_database_tables(self) -> List[str]:
        """دریافت لیست جداول دیتابیس"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            tables = [row[0] for row in cursor.fetchall()]
            conn.close()
            return tables
        except Exception as e:
            self.logger.error(f"Error getting tables: {e}")
            return []
    
    def get_backup_list(self) -> List[Dict[str, Any]]:
        """دریافت لیست پشتیبان‌ها"""
        backups = []
        
        try:
            for filename in os.listdir(self.backup_dir):
                if filename.endswith('.db') and filename.startswith('backup_'):
                    backup_path = os.path.join(self.backup_dir, filename)
                    meta_filename = filename.replace('.db', '.meta')
                    meta_path = os.path.join(self.backup_dir, meta_filename)
                    
                    backup_info = {
                        "filename": filename,
                        "path": backup_path,
                        "size": os.path.getsize(backup_path),
                        "created_at": datetime.fromtimestamp(os.path.getctime(backup_path)).isoformat(),
                        "description": "",
                        "created_by": "unknown"
                    }
                    
                    # بارگذاری اطلاعات متا
                    if os.path.exists(meta_path):
                        try:
                            with open(meta_path, 'r', encoding='utf-8') as f:
                                meta_data = json.load(f)
                                backup_info.update(meta_data)
                        except Exception as e:
                            self.logger.error(f"Error loading meta for {filename}: {e}")
                    
                    backups.append(backup_info)
            
            # مرتب‌سازی بر اساس تاریخ
            backups.sort(key=lambda x: x["created_at"], reverse=True)
            
        except Exception as e:
            self.logger.error(f"Error getting backup list: {e}")
        
        return backups
    
    def restore_backup(self, backup_path: str, restore_type: str = "replace", user: str = "system") -> Tuple[bool, str]:
        """بازگردانی پشتیبان"""
        try:
            if not os.path.exists(backup_path):
                return False, "فایل پشتیبان یافت نشد"
            
            if restore_type == "replace":
                # جایگزینی کامل دیتابیس
                if os.path.exists(self.db_path):
                    # ایجاد پشتیبان از دیتابیس فعلی
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    current_backup = os.path.join(self.backup_dir, f"pre_restore_{timestamp}.db")
                    shutil.copy2(self.db_path, current_backup)
                
                # جایگزینی
                shutil.copy2(backup_path, self.db_path)
                
                self.logger.info(f"Database replaced with backup by {user}")
                return True, "دیتابیس با موفقیت بازگردانی شد"
                
            elif restore_type == "merge":
                # ادغام با دیتابیس موجود
                return self.merge_backup(backup_path, user)
            
            else:
                return False, "نوع بازگردانی نامعتبر است"
                
        except Exception as e:
            self.logger.error(f"Error restoring backup: {e}")
            return False, f"خطا در بازگردانی: {str(e)}"
    
    def merge_backup(self, backup_path: str, user: str) -> Tuple[bool, str]:
        """ادغام پشتیبان با دیتابیس موجود"""
        try:
            # اتصال به دیتابیس‌ها
            main_conn = sqlite3.connect(self.db_path)
            backup_conn = sqlite3.connect(backup_path)
            
            main_cursor = main_conn.cursor()
            backup_cursor = backup_conn.cursor()
            
            # دریافت جداول پشتیبان
            backup_cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            backup_tables = [row[0] for row in backup_cursor.fetchall()]
            
            merged_count = 0
            
            for table in backup_tables:
                try:
                    # دریافت ساختار جدول
                    backup_cursor.execute(f"PRAGMA table_info({table})")
                    columns = backup_cursor.fetchall()
                    column_names = [col[1] for col in columns]
                    
                    # بررسی وجود جدول در دیتابیس اصلی
                    main_cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'")
                    if not main_cursor.fetchone():
                        # ایجاد جدول جدید
                        backup_cursor.execute(f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table}'")
                        create_sql = backup_cursor.fetchone()[0]
                        main_cursor.execute(create_sql)
                    
                    # کپی داده‌ها
                    backup_cursor.execute(f"SELECT * FROM {table}")
                    rows = backup_cursor.fetchall()
                    
                    for row in rows:
                        placeholders = ','.join(['?' for _ in row])
                        try:
                            main_cursor.execute(f"INSERT OR IGNORE INTO {table} VALUES ({placeholders})", row)
                            merged_count += 1
                        except Exception as e:
                            self.logger.warning(f"Error inserting row in {table}: {e}")
                
                except Exception as e:
                    self.logger.error(f"Error merging table {table}: {e}")
            
            main_conn.commit()
            main_conn.close()
            backup_conn.close()
            
            self.logger.info(f"Backup merged by {user}, {merged_count} records added")
            return True, f"پشتیبان با موفقیت ادغام شد. {merged_count} رکورد اضافه شد"
            
        except Exception as e:
            self.logger.error(f"Error merging backup: {e}")
            return False, f"خطا در ادغام پشتیبان: {str(e)}"
    
    def cleanup_old_backups(self):
        """پاکسازی پشتیبان‌های قدیمی"""
        try:
            max_backups = self.config.get("max_backups", 10)
            backups = self.get_backup_list()
            
            if len(backups) > max_backups:
                # حذف پشتیبان‌های قدیمی
                for backup in backups[max_backups:]:
                    try:
                        os.remove(backup["path"])
                        
                        # حذف فایل متا
                        meta_filename = backup["filename"].replace('.db', '.meta')
                        meta_path = os.path.join(self.backup_dir, meta_filename)
                        if os.path.exists(meta_path):
                            os.remove(meta_path)
                        
                        self.logger.info(f"Old backup removed: {backup['filename']}")
                    except Exception as e:
                        self.logger.error(f"Error removing old backup {backup['filename']}: {e}")
                        
        except Exception as e:
            self.logger.error(f"Error cleaning up old backups: {e}")
    
    def validate_backup(self, backup_path: str) -> Tuple[bool, str]:
        """اعتبارسنجی پشتیبان"""
        try:
            if not os.path.exists(backup_path):
                return False, "فایل پشتیبان یافت نشد"
            
            # بررسی ساختار دیتابیس
            conn = sqlite3.connect(backup_path)
            cursor = conn.cursor()
            
            # بررسی جداول اصلی
            required_tables = ["rooms", "users", "datacenters"]
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            existing_tables = [row[0] for row in cursor.fetchall()]
            
            missing_tables = [table for table in required_tables if table not in existing_tables]
            
            conn.close()
            
            if missing_tables:
                return False, f"جداول ضروری یافت نشد: {', '.join(missing_tables)}"
            
            return True, "پشتیبان معتبر است"
            
        except Exception as e:
            self.logger.error(f"Error validating backup: {e}")
            return False, f"خطا در اعتبارسنجی: {str(e)}"

class EnhancedBackupDialog:
    """دیالوگ مدیریت پشتیبان‌گیری پیشرفته"""
    
    def __init__(self, parent, backup_manager: EnhancedBackupManager, current_user: str):
        self.parent = parent
        self.backup_manager = backup_manager
        self.current_user = current_user
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("مدیریت پشتیبان‌گیری دیتابیس")
        self.dialog.geometry("900x700")
        self.dialog.resizable(True, True)
        
        self.setup_ui()
        self.refresh_backup_list()
    
    def setup_ui(self):
        """راه‌اندازی رابط کاربری"""
        # Frame اصلی
        main_frame = ttk.Frame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # عنوان
        title_label = ttk.Label(main_frame, text="مدیریت پشتیبان‌گیری دیتابیس", font=("Vazirmatn", 16, "bold"))
        title_label.pack(pady=(0, 20))
        
        # دکمه‌های عملیات
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x", pady=(0, 10))
        
        ttk.Button(button_frame, text="💾 ایجاد پشتیبان جدید", command=self.create_backup).pack(side="left", padx=5)
        ttk.Button(button_frame, text="📁 انتخاب فایل پشتیبان", command=self.select_backup_file).pack(side="left", padx=5)
        ttk.Button(button_frame, text="🔄 به‌روزرسانی", command=self.refresh_backup_list).pack(side="left", padx=5)
        ttk.Button(button_frame, text="⚙️ تنظیمات", command=self.show_settings).pack(side="left", padx=5)
        
        # جدول پشتیبان‌ها
        self.create_backup_table(main_frame)
    
    def create_backup_table(self, parent):
        """ایجاد جدول پشتیبان‌ها"""
        # Frame جدول
        table_frame = ttk.Frame(parent)
        table_frame.pack(fill="both", expand=True)
        
        # ستون‌ها
        columns = ("نام فایل", "تاریخ ایجاد", "اندازه", "ایجاد شده توسط", "توضیحات", "عملیات")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        # تنظیم ستون‌ها
        column_widths = [150, 150, 100, 120, 200, 150]
        for i, col in enumerate(columns):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=column_widths[i], anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # انتخاب ردیف
        self.tree.bind("<<TreeviewSelect>>", self.on_backup_select)
    
    def refresh_backup_list(self):
        """به‌روزرسانی لیست پشتیبان‌ها"""
        # پاک کردن جدول
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # دریافت پشتیبان‌ها
        backups = self.backup_manager.get_backup_list()
        
        # اضافه کردن به جدول
        for backup in backups:
            # تبدیل اندازه به فرمت خوانا
            size_mb = backup['size'] / (1024 * 1024)
            size_text = f"{size_mb:.1f} MB"
            
            # تبدیل تاریخ
            created_at = backup['created_at'][:19] if backup['created_at'] else ""
            
            # دکمه‌های عملیات
            actions_frame = ttk.Frame()
            ttk.Button(actions_frame, text="بازگردانی", 
                      command=lambda b=backup: self.restore_backup(b)).pack(side="left", padx=2)
            ttk.Button(actions_frame, text="حذف", 
                      command=lambda b=backup: self.delete_backup(b)).pack(side="left", padx=2)
            
            self.tree.insert("", "end", values=(
                backup['filename'],
                created_at,
                size_text,
                backup.get('created_by', 'unknown'),
                backup.get('description', ''),
                "عملیات"
            ))
    
    def on_backup_select(self, event):
        """انتخاب پشتیبان"""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            self.selected_backup = item['values'][0]  # نام فایل
        else:
            self.selected_backup = None
    
    def create_backup(self):
        """ایجاد پشتیبان جدید"""
        # دیالوگ توضیحات
        description = tk.simpledialog.askstring("توضیحات", "توضیحات پشتیبان (اختیاری):")
        
        success, message = self.backup_manager.create_backup(description, self.current_user)
        
        if success:
            messagebox.showinfo("موفقیت", message)
            self.refresh_backup_list()
        else:
            messagebox.showerror("خطا", message)
    
    def select_backup_file(self):
        """انتخاب فایل پشتیبان"""
        file_path = filedialog.askopenfilename(
            title="انتخاب فایل پشتیبان",
            filetypes=[("SQLite Database", "*.db"), ("All Files", "*.*")]
        )
        
        if file_path:
            self.restore_backup_file(file_path)
    
    def restore_backup(self, backup_info: Dict):
        """بازگردانی پشتیبان"""
        backup_path = backup_info['path']
        
        # انتخاب نوع بازگردانی
        restore_type = tk.simpledialog.askstring(
            "نوع بازگردانی",
            "نوع بازگردانی را انتخاب کنید:\n'replace' برای جایگزینی کامل\n'merge' برای ادغام",
            initialvalue="replace"
        )
        
        if restore_type not in ["replace", "merge"]:
            messagebox.showerror("خطا", "نوع بازگردانی نامعتبر است")
            return
        
        # تأیید
        if restore_type == "replace":
            if not messagebox.askyesno("تأیید", "آیا از جایگزینی کامل دیتابیس اطمینان دارید؟"):
                return
        else:
            if not messagebox.askyesno("تأیید", "آیا از ادغام پشتیبان با دیتابیس موجود اطمینان دارید؟"):
                return
        
        success, message = self.backup_manager.restore_backup(backup_path, restore_type, self.current_user)
        
        if success:
            messagebox.showinfo("موفقیت", message)
        else:
            messagebox.showerror("خطا", message)
    
    def restore_backup_file(self, file_path: str):
        """بازگردانی از فایل انتخاب شده"""
        # اعتبارسنجی
        valid, message = self.backup_manager.validate_backup(file_path)
        if not valid:
            messagebox.showerror("خطا", message)
            return
        
        # انتخاب نوع بازگردانی
        restore_type = tk.simpledialog.askstring(
            "نوع بازگردانی",
            "نوع بازگردانی را انتخاب کنید:\n'replace' برای جایگزینی کامل\n'merge' برای ادغام",
            initialvalue="replace"
        )
        
        if restore_type not in ["replace", "merge"]:
            messagebox.showerror("خطا", "نوع بازگردانی نامعتبر است")
            return
        
        # تأیید
        if restore_type == "replace":
            if not messagebox.askyesno("تأیید", "آیا از جایگزینی کامل دیتابیس اطمینان دارید؟"):
                return
        else:
            if not messagebox.askyesno("تأیید", "آیا از ادغام پشتیبان با دیتابیس موجود اطمینان دارید؟"):
                return
        
        success, message = self.backup_manager.restore_backup(file_path, restore_type, self.current_user)
        
        if success:
            messagebox.showinfo("موفقیت", message)
        else:
            messagebox.showerror("خطا", message)
    
    def delete_backup(self, backup_info: Dict):
        """حذف پشتیبان"""
        if not messagebox.askyesno("تأیید", f"آیا از حذف پشتیبان '{backup_info['filename']}' اطمینان دارید؟"):
            return
        
        try:
            os.remove(backup_info['path'])
            
            # حذف فایل متا
            meta_filename = backup_info['filename'].replace('.db', '.meta')
            meta_path = os.path.join(self.backup_manager.backup_dir, meta_filename)
            if os.path.exists(meta_path):
                os.remove(meta_path)
            
            messagebox.showinfo("موفقیت", "پشتیبان با موفقیت حذف شد")
            self.refresh_backup_list()
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در حذف پشتیبان: {str(e)}")
    
    def show_settings(self):
        """نمایش تنظیمات"""
        SettingsDialog(self.dialog, self.backup_manager, self.refresh_backup_list)

class SettingsDialog:
    """دیالوگ تنظیمات پشتیبان‌گیری"""
    
    def __init__(self, parent, backup_manager: EnhancedBackupManager, callback):
        self.parent = parent
        self.backup_manager = backup_manager
        self.callback = callback
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("تنظیمات پشتیبان‌گیری")
        self.dialog.geometry("400x300")
        self.dialog.resizable(False, False)
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.setup_ui()
    
    def setup_ui(self):
        """راه‌اندازی رابط کاربری"""
        main_frame = ttk.Frame(self.dialog)
        main_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # عنوان
        ttk.Label(main_frame, text="تنظیمات پشتیبان‌گیری", font=("Vazirmatn", 14, "bold")).pack(pady=(0, 20))
        
        # تنظیمات
        settings_frame = ttk.LabelFrame(main_frame, text="تنظیمات")
        settings_frame.pack(fill="x", pady=(0, 20))
        
        # پشتیبان‌گیری خودکار
        self.auto_backup_var = tk.BooleanVar(value=self.backup_manager.config.get("auto_backup", True))
        ttk.Checkbutton(settings_frame, text="پشتیبان‌گیری خودکار", variable=self.auto_backup_var).pack(anchor="w", padx=10, pady=5)
        
        # فاصله زمانی
        ttk.Label(settings_frame, text="فاصله زمانی (ساعت):").pack(anchor="w", padx=10, pady=(10, 0))
        self.interval_var = tk.StringVar(value=str(self.backup_manager.config.get("backup_interval_hours", 24)))
        ttk.Entry(settings_frame, textvariable=self.interval_var, width=10).pack(anchor="w", padx=10, pady=5)
        
        # حداکثر تعداد پشتیبان‌ها
        ttk.Label(settings_frame, text="حداکثر تعداد پشتیبان‌ها:").pack(anchor="w", padx=10, pady=(10, 0))
        self.max_backups_var = tk.StringVar(value=str(self.backup_manager.config.get("max_backups", 10)))
        ttk.Entry(settings_frame, textvariable=self.max_backups_var, width=10).pack(anchor="w", padx=10, pady=5)
        
        # فشرده‌سازی
        self.compression_var = tk.BooleanVar(value=self.backup_manager.config.get("backup_compression", False))
        ttk.Checkbutton(settings_frame, text="فشرده‌سازی پشتیبان‌ها", variable=self.compression_var).pack(anchor="w", padx=10, pady=5)
        
        # دکمه‌ها
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x")
        
        ttk.Button(button_frame, text="ذخیره", command=self.save_settings).pack(side="left", padx=5)
        ttk.Button(button_frame, text="انصراف", command=self.dialog.destroy).pack(side="left", padx=5)
    
    def save_settings(self):
        """ذخیره تنظیمات"""
        try:
            self.backup_manager.config["auto_backup"] = self.auto_backup_var.get()
            self.backup_manager.config["backup_interval_hours"] = int(self.interval_var.get())
            self.backup_manager.config["max_backups"] = int(self.max_backups_var.get())
            self.backup_manager.config["backup_compression"] = self.compression_var.get()
            
            self.backup_manager.save_config()
            
            messagebox.showinfo("موفقیت", "تنظیمات با موفقیت ذخیره شد")
            self.dialog.destroy()
            
        except ValueError:
            messagebox.showerror("خطا", "لطفاً مقادیر عددی را به درستی وارد کنید")
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ذخیره تنظیمات: {str(e)}")

def show_enhanced_backup_management(parent, db_path: str, current_user: str, backup_path: str = None):
    """نمایش مدیریت پشتیبان‌گیری پیشرفته"""
    try:
        # استفاده از مسیر سفارشی اگر ارائه شده باشد
        if backup_path:
            backup_manager = EnhancedBackupManager(db_path, backup_path)
        else:
            backup_manager = EnhancedBackupManager(db_path)
        
        EnhancedBackupDialog(parent, backup_manager, current_user)
    except Exception as e:
        messagebox.showerror("خطا", f"خطا در نمایش مدیریت پشتیبان‌گیری: {str(e)}")
        logging.error(f"Backup management error: {e}") 