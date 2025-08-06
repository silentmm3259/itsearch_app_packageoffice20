"""
User Management Module

This module provides functionality for managing user accounts, including
creation, updating, and role management. It integrates with the security
system and uses the centralized configuration.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import logging
from datetime import datetime
from typing import List, Tuple, Optional, Dict, Any

# Import configuration and security modules
from config import DB_NAME, logger, DEFAULT_LANGUAGE
try:
    from core_auth_system import auth_system, AuthenticationError, AccountLockedError
    from security import SecurityManager
except ImportError:
    # Fallback imports
    auth_system = None
    from security import SecurityManager
    class AuthenticationError(Exception):
        pass
    class AccountLockedError(Exception):
        pass

# Import translation function
try:
    from lang import get_text
except ImportError:
    def get_text(lang: str, key: str, **kwargs) -> str:
        """Fallback translation function if lang module is not available."""
        translations = {
            "user_creation_error": "خطا در ایجاد کاربر",
            "password_changed_success": "رمز عبور با موفقیت تغییر یافت",
            "password_change_error": "خطا در تغییر رمز عبور",
            "invalid_role": "نقش نامعتبر است",
            "role_changed_success": "نقش کاربر با موفقیت به‌روزرسانی شد",
            "user_not_found": "کاربر یافت نشد",
            "user_deleted": "کاربر با موفقیت حذف شد",
            "delete_error": "خطا در حذف کاربر",
            "user_management_title": "مدیریت کاربران",
            "create_user": "ایجاد کاربر جدید",
            "edit_user": "ویرایش کاربر",
            "username": "نام کاربری",
            "password": "رمز عبور",
            "role": "نقش",
            "admin": "مدیر",
            "user": "کاربر",
            "active": "فعال",
            "inactive": "غیرفعال",
            "save": "ذخیره",
            "cancel": "انصراف",
            "delete": "حذف",
            "unlock": "باز کردن قفل",
            "confirm_delete": "آیا از حذف این کاربر اطمینان دارید؟",
            "confirm_unlock": "آیا از باز کردن قفل این کاربر اطمینان دارید؟",
            "operation_success": "عملیات با موفقیت انجام شد",
            "operation_failed": "خطا در انجام عملیات"
        }
        return translations.get(key, key).format(**kwargs)

# Security logging
try:
    from enhanced_logging import log_security_event
except ImportError:
    def log_security_event(event_type: str, username: str, details: Dict[str, Any] = None) -> None:
        """Fallback security logging function."""
        log_msg = f"Security Event: {event_type} - User: {username}"
        if details:
            log_msg += f" - Details: {details}"
        logger.warning(log_msg)

class UserManager:
    """
    A class to manage user accounts and their permissions.
    Handles user creation, updates, role management, and account status.
    """
    
    def __init__(self, security_manager: SecurityManager = None, language: str = None):
        """
        Initialize the UserManager with a security manager and language.
        
        Args:
            security_manager: An instance of SecurityManager for security operations.
            language: Language code for translations (defaults to config.DEFAULT_LANGUAGE).
        """
        self.security_manager = security_manager or SecurityManager()
        self.core_auth = auth_system
        self.language = language or DEFAULT_LANGUAGE
        self.logger = logging.getLogger("user_manager")
        
        if not self.core_auth:
            self.logger.warning("Core authentication system not available, using legacy mode")
        
    def get_all_users(self) -> List[Dict[str, Any]]:
        """
        Retrieve all users except the root user.
        
        Returns:
            A list of dictionaries containing user information.
        """
        try:
            conn = sqlite3.connect(DB_NAME)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    username, 
                    role, 
                    created_at, 
                    last_login, 
                    is_active,
                    password_changed,
                    (SELECT COUNT(*) FROM login_attempts 
                     WHERE username = secure_users.username AND 
                           locked_until > CURRENT_TIMESTAMP) as is_locked
                FROM secure_users
                WHERE username != 'ROOT'
                ORDER BY created_at DESC
            ''')
            
            # Convert rows to dictionaries for easier access
            users = [dict(row) for row in cursor.fetchall()]
            return users
            
        except sqlite3.Error as e:
            self.logger.error(f"Failed to get users: {e}")
            raise RuntimeError(get_text(self.language, "user_retrieval_error"))
        finally:
            if 'conn' in locals():
                conn.close()
    
    def get_user_details(self, username: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve detailed information about a specific user.
        
        Args:
            username: The username to look up.
            
        Returns:
            A dictionary containing the user's details, or None if not found.
        """
        if not username:
            raise ValueError("Username cannot be empty")
            
        try:
            conn = sqlite3.connect(DB_NAME)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT 
                    username, 
                    role, 
                    created_at, 
                    last_login, 
                    is_active,
                    password_changed,
                    (SELECT COUNT(*) FROM login_attempts 
                     WHERE username = ? AND 
                           locked_until > CURRENT_TIMESTAMP) as is_locked
                FROM secure_users
                WHERE username = ?
            ''', (username, username))
            
            row = cursor.fetchone()
            if not row:
                return None
                
            return dict(row)
            
        except sqlite3.Error as e:
            self.logger.error(f"Database error getting user details for {username}: {e}")
            raise RuntimeError(get_text(self.language, "user_retrieval_error"))
        finally:
            if 'conn' in locals():
                conn.close()
    
    def create_user(
        self, 
        username: str, 
        password: str, 
        role: str = "user",
        created_by: str = "system",
        force_password_change: bool = True
    ) -> Tuple[bool, str]:
        """
        Create a new user account.
        
        Args:
            username: The username for the new account.
            password: The password for the new account.
            role: The role to assign (default: 'user').
            created_by: The username of the creator (for logging).
            force_password_change: Whether to force password change on first login.
            
        Returns:
            A tuple of (success, message) indicating the result.
        """
        if not username or not password:
            return False, get_text(self.language, "missing_credentials")
            
        # Validate role
        if role not in ["guest", "admin"]:
            return False, get_text(self.language, "invalid_role")
            
        try:
            # Use core authentication system if available
            if self.core_auth:
                # Map 'guest' to 'user' for backend compatibility
                backend_role = "user" if role == "guest" else role
                success, message = self.core_auth.create_user(
                    username=username,
                    password=password,
                    role=backend_role,
                    require_password_change=force_password_change
                )
            else:
                # Fallback to security manager
                success = self.security_manager.create_user(
                    username=username,
                    password=password,
                    role=role
                )
                message = get_text(self.language, "user_created_success") if success else get_text(self.language, "user_creation_error")
            
            if success:
                log_security_event(
                    'user_created', 
                    username, 
                    {'role': role, 'created_by': created_by}
                )
                self.logger.info(f"User created: {username} (Role: {role})")
            
            return success, message
            
        except Exception as e:
            self.logger.error(f"Failed to create user {username}: {e}")
            return False, f"{get_text(self.language, 'user_creation_error')}: {str(e)}"
    
    def update_user_password(
        self, 
        username: str, 
        new_password: str, 
        changed_by: str = "system"
    ) -> Tuple[bool, str]:
        """
        Update a user's password.
        
        Args:
            username: The username of the account to update.
            new_password: The new password to set.
            changed_by: The username of who is making the change (for logging).
            
        Returns:
            A tuple of (success, message) indicating the result.
        """
        if not username or not new_password:
            return False, get_text(self.language, "missing_credentials")
            
        try:
            # Use core authentication system if available
            if self.core_auth:
                success, message = self.core_auth.reset_password(username, new_password)
            else:
                # Fallback to security manager
                success, message = self.security_manager.reset_password(username, new_password)
            
            if success:
                log_security_event(
                    'password_changed', 
                    username, 
                    {'changed_by': changed_by}
                )
                self.logger.info(f"Password updated for user: {username}")
                return True, get_text(self.language, "password_changed_success")
            else:
                return False, message
                
        except Exception as e:
            self.logger.error(f"Failed to update password for {username}: {e}")
            return False, f"{get_text(self.language, 'password_change_error')}: {str(e)}"
    
    def update_user_role(
        self, 
        username: str, 
        new_role: str, 
        changed_by: str = "system"
    ) -> Tuple[bool, str]:
        """
        Update a user's role.
        
        Args:
            username: The username of the account to update.
            new_role: The new role to assign (must be 'user' or 'admin').
            changed_by: The username of who is making the change (for logging).
            
        Returns:
            A tuple of (success, message) indicating the result.
        """
        if not username or not new_role:
            return False, get_text(self.language, "missing_parameters")
            
        # Validate role
        if new_role not in ["user", "admin"]:
            return False, get_text(self.language, "invalid_role")
            
        try:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            
            # First, check if the user exists
            cursor.execute('SELECT username FROM secure_users WHERE username = ?', (username,))
            if not cursor.fetchone():
                return False, get_text(self.language, "user_not_found")
            
            # Update the role
            cursor.execute('''
                UPDATE secure_users
                SET role = ?
                WHERE username = ?
            ''', (new_role, username))
            
            if cursor.rowcount > 0:
                conn.commit()
                log_security_event(
                    'role_changed', 
                    username, 
                    {'new_role': new_role, 'changed_by': changed_by}
                )
                self.logger.info(f"Role updated for {username} to {new_role}")
                return True, get_text(self.language, "role_changed_success")
            else:
                conn.close()
                return False, get_text(self.language, "user_not_found")
                
        except sqlite3.Error as e:
            self.logger.error(f"Database error updating role for {username}: {e}")
            return False, f"{get_text(self.language, 'role_change_error')}: {str(e)}"
        finally:
            if 'conn' in locals():
                conn.close()
    
    def delete_user(self, username: str, deleted_by: str = "system") -> Tuple[bool, str]:
        """
        Delete a user account.
        
        Args:
            username: The username of the account to delete.
            deleted_by: The username of who is performing the deletion (for logging).
            
        Returns:
            A tuple of (success, message) indicating the result.
        """
        if not username:
            return False, get_text(self.language, "missing_username")
            
        if username == 'ROOT':
            return False, get_text(self.language, "cannot_delete_root")
            
        try:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            
            # First, check if the user exists
            cursor.execute('SELECT username FROM secure_users WHERE username = ?', (username,))
            if not cursor.fetchone():
                return False, get_text(self.language, "user_not_found")
            
            # Delete the user
            cursor.execute('DELETE FROM secure_users WHERE username = ?', (username,))
            
            if cursor.rowcount > 0:
                conn.commit()
                log_security_event(
                    'user_deleted', 
                    username, 
                    {'deleted_by': deleted_by}
                )
                self.logger.warning(f"User deleted: {username}")
                return True, get_text(self.language, "user_deleted")
            else:
                return False, get_text(self.language, "user_not_found")
                
        except sqlite3.Error as e:
            self.logger.error(f"Failed to delete user {username}: {e}")
            return False, f"{get_text(self.language, 'delete_error')}: {str(e)}"
        finally:
            if 'conn' in locals():
                conn.close()
    
    def toggle_user_status(
        self, 
        username: str, 
        is_active: bool, 
        changed_by: str = "system"
    ) -> Tuple[bool, str]:
        """
        Toggle a user's active status.
        
        Args:
            username: The username of the account to update.
            is_active: The new active status (True/False).
            changed_by: The username of who is making the change (for logging).
            
        Returns:
            A tuple of (success, message) indicating the result.
        """
        if not username:
            return False, get_text(self.language, "missing_username")
            
        if username == 'ROOT':
            return False, get_text(self.language, "cannot_modify_root")
            
        try:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            
            # First, check if the user exists
            cursor.execute('SELECT username FROM secure_users WHERE username = ?', (username,))
            if not cursor.fetchone():
                return False, get_text(self.language, "user_not_found")
            
            # Update the status
            cursor.execute('''
                UPDATE secure_users
                SET is_active = ?
                WHERE username = ?
            ''', (1 if is_active else 0, username))
            
            if cursor.rowcount > 0:
                conn.commit()
                
                status = 'activated' if is_active else 'deactivated'
                log_security_event(
                    'user_status_changed', 
                    username, 
                    {'status': status, 'changed_by': changed_by}
                )
                self.logger.info(f"User {username} {status}")
                return True, get_text(self.language, f"user_{status}")
            else:
                return False, get_text(self.language, "user_not_found")
                
        except sqlite3.Error as e:
            self.logger.error(f"Failed to toggle status for user {username}: {e}")
            return False, f"{get_text(self.language, 'status_change_error')}: {str(e)}"
        finally:
            if 'conn' in locals():
                conn.close()

class UserManagementDialog:
    def __init__(self, parent, db_name: str, security_manager, language: str = "en"):
        self.parent = parent
        self.db_name = db_name
        self.security_manager = security_manager
        self.language = language
        self.user_manager = UserManager(db_name, security_manager, language)
        
        # ایجاد پنجره
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(get_text(language, "user_management_title"))
        self.dialog.geometry("800x600")
        self.dialog.resizable(True, True)
        
        # مرکز قرار دادن پنجره
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.setup_ui()
        self.refresh_user_list()
    
    def setup_ui(self):
        """راه‌اندازی رابط کاربری"""
        # فریم اصلی
        main_frame = ttk.Frame(self.dialog, padding="10")
        main_frame.pack(fill="both", expand=True)
        
        # عنوان
        title_label = ttk.Label(
            main_frame,
            text=get_text(self.language, "user_management_title"),
            font=("Segoe UI", 16, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        # فریم دکمه‌ها
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x", pady=(0, 10))
        
        # دکمه‌های عملیات
        ttk.Button(
            button_frame,
            text=get_text(self.language, "create_user"),
            command=self.show_create_user_dialog
        ).pack(side="left", padx=(0, 10))
        
        ttk.Button(
            button_frame,
            text=get_text(self.language, "edit_user"),
            command=self.show_edit_user_dialog
        ).pack(side="left", padx=(0, 10))
        
        ttk.Button(
            button_frame,
            text=get_text(self.language, "unlock_user"),
            command=self.unlock_selected_user
        ).pack(side="left", padx=(0, 10))
        
        ttk.Button(
            button_frame,
            text=get_text(self.language, "delete_user"),
            command=self.delete_selected_user
        ).pack(side="left", padx=(0, 10))
        
        ttk.Button(
            button_frame,
            text=get_text(self.language, "refresh"),
            command=self.refresh_user_list
        ).pack(side="right")
        
        # جدول کاربران
        self.create_user_table(main_frame)
    
    def create_user_table(self, parent):
        """ایجاد جدول کاربران"""
        # فریم جدول
        table_frame = ttk.Frame(parent)
        table_frame.pack(fill="both", expand=True)
        
        # ستون‌های جدول
        columns = (
            "username",
            "role", 
            "status",
            "created_at",
            "last_login",
            "login_attempts"
        )
        
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        # تنظیم ستون‌ها
        column_headers = {
            "username": get_text(self.language, "username"),
            "role": get_text(self.language, "role"),
            "status": get_text(self.language, "status"),
            "created_at": get_text(self.language, "created_at"),
            "last_login": get_text(self.language, "last_login"),
            "login_attempts": get_text(self.language, "login_attempts")
        }
        
        for col in columns:
            self.tree.heading(col, text=column_headers[col])
            self.tree.column(col, width=120, minwidth=100)
        
        # اسکرول‌بار
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # قرار دادن جدول و اسکرول‌بار
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # انتخاب ردیف
        self.tree.bind("<<TreeviewSelect>>", self.on_user_select)
    
    def refresh_user_list(self):
        """به‌روزرسانی لیست کاربران"""
        # پاک کردن جدول
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # دریافت کاربران
        users = self.user_manager.get_all_users()
        
        for user in users:
            username, role, created_at, last_login, is_active = user
            
            # دریافت تعداد تلاش‌های ورود
            attempts, locked_until = self.user_manager.get_login_attempts(username)
            
            # وضعیت
            status = get_text(self.language, "active") if is_active else get_text(self.language, "inactive")
            if locked_until:
                status = get_text(self.language, "locked")
            
            # فرمت تاریخ‌ها
            created_str = created_at[:10] if created_at else "-"
            last_login_str = last_login[:10] if last_login else "-"
            
            # اضافه کردن به جدول
            self.tree.insert("", "end", values=(
                username,
                role,
                status,
                created_str,
                last_login_str,
                f"{attempts}/5"
            ))
    
    def on_user_select(self, event):
        """رویداد انتخاب کاربر"""
        selection = self.tree.selection()
        if selection:
            self.selected_user = self.tree.item(selection[0])["values"][0]
        else:
            self.selected_user = None
    
    def show_create_user_dialog(self):
        """نمایش دیالوگ ایجاد کاربر"""
        CreateUserDialog(self.dialog, self.user_manager, self.language, self.refresh_user_list)
    
    def show_edit_user_dialog(self):
        """نمایش دیالوگ ویرایش کاربر"""
        if not hasattr(self, 'selected_user') or not self.selected_user:
            messagebox.showwarning(
                get_text(self.language, "warning"),
                get_text(self.language, "select_user_first")
            )
            return
        
        EditUserDialog(self.dialog, self.user_manager, self.selected_user, self.language, self.refresh_user_list)
    
    def unlock_selected_user(self):
        """باز کردن قفل کاربر انتخاب شده"""
        if not hasattr(self, 'selected_user') or not self.selected_user:
            messagebox.showwarning(
                get_text(self.language, "warning"),
                get_text(self.language, "select_user_first")
            )
            return
        
        success, message = self.user_manager.unlock_user(self.selected_user)
        if success:
            messagebox.showinfo(get_text(self.language, "success"), message)
            self.refresh_user_list()
        else:
            messagebox.showerror(get_text(self.language, "error"), message)
    
    def delete_selected_user(self):
        """حذف کاربر انتخاب شده"""
        if not hasattr(self, 'selected_user') or not self.selected_user:
            messagebox.showwarning(
                get_text(self.language, "warning"),
                get_text(self.language, "select_user_first")
            )
            return
        
        # تأیید حذف
        confirm = messagebox.askyesno(
            get_text(self.language, "confirm_delete_title"),
            get_text(self.language, "confirm_delete_user").format(self.selected_user)
        )
        
        if confirm:
            success, message = self.user_manager.delete_user(self.selected_user)
            if success:
                messagebox.showinfo(get_text(self.language, "success"), message)
                self.refresh_user_list()
            else:
                messagebox.showerror(get_text(self.language, "error"), message)

class CreateUserDialog:
    def __init__(self, parent, user_manager, language: str, callback):
        self.parent = parent
        self.user_manager = user_manager
        self.language = language
        self.callback = callback
        
        # ایجاد پنجره
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(get_text(language, "create_user"))
        self.dialog.geometry("400x300")
        self.dialog.resizable(False, False)
        
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.setup_ui()
    
    def setup_ui(self):
        """راه‌اندازی رابط کاربری"""
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill="both", expand=True)
        
        # عنوان
        title_label = ttk.Label(
            main_frame,
            text=get_text(self.language, "create_user"),
            font=("Segoe UI", 14, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        # فرم
        form_frame = ttk.Frame(main_frame)
        form_frame.pack(fill="both", expand=True)
        
        # نام کاربری
        ttk.Label(form_frame, text=get_text(self.language, "username")).grid(row=0, column=0, sticky="w", pady=5)
        self.username_entry = ttk.Entry(form_frame, width=30)
        self.username_entry.grid(row=0, column=1, padx=(10, 0), pady=5)
        
        # رمز عبور
        ttk.Label(form_frame, text=get_text(self.language, "password")).grid(row=1, column=0, sticky="w", pady=5)
        self.password_entry = ttk.Entry(form_frame, width=30, show="*")
        self.password_entry.grid(row=1, column=1, padx=(10, 0), pady=5)
        
        # تأیید رمز عبور
        ttk.Label(form_frame, text=get_text(self.language, "confirm_password")).grid(row=2, column=0, sticky="w", pady=5)
        self.confirm_password_entry = ttk.Entry(form_frame, width=30, show="*")
        self.confirm_password_entry.grid(row=2, column=1, padx=(10, 0), pady=5)
        
        # نقش
        ttk.Label(form_frame, text=get_text(self.language, "role")).grid(row=3, column=0, sticky="w", pady=5)
        self.role_var = tk.StringVar(value="guest")
        role_combo = ttk.Combobox(form_frame, textvariable=self.role_var, width=27, state="readonly")
        role_combo['values'] = ("guest", "admin")
        role_combo.grid(row=3, column=1, padx=(10, 0), pady=5)
        
        # دکمه‌ها
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill="x", pady=(20, 0))
        
        ttk.Button(
            button_frame,
            text=get_text(self.language, "create"),
            command=self.create_user
        ).pack(side="left", padx=(0, 10))
        
        ttk.Button(
            button_frame,
            text=get_text(self.language, "cancel"),
            command=self.dialog.destroy
        ).pack(side="left")
    
    def create_user(self):
        """ایجاد کاربر"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get()
        confirm_password = self.confirm_password_entry.get()
        role = self.role_var.get()
        
        # اعتبارسنجی
        if not username or not password:
            messagebox.showerror(
                get_text(self.language, "error"),
                get_text(self.language, "fill_all_fields")
            )
            return
        
        if password != confirm_password:
            messagebox.showerror(
                get_text(self.language, "error"),
                get_text(self.language, "passwords_not_match")
            )
            return
        
        # ایجاد کاربر
        success, message = self.user_manager.create_user(username, password, role)
        if success:
            messagebox.showinfo(get_text(self.language, "success"), message)
            self.dialog.destroy()
            self.callback()
        else:
            messagebox.showerror(get_text(self.language, "error"), message)

class EditUserDialog:
    def __init__(self, parent, user_manager, username: str, language: str, callback):
        self.parent = parent
        self.user_manager = user_manager
        self.username = username
        self.language = language
        self.callback = callback
        
        # دریافت جزئیات کاربر
        self.user_details = user_manager.get_user_details(username)
        
        # ایجاد پنجره
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(get_text(language, "edit_user"))
        self.dialog.geometry("450x500")
        self.dialog.resizable(False, False)
        
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self.setup_ui()
    
    def setup_ui(self):
        """راه‌اندازی رابط کاربری"""
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill="both", expand=True)
        
        # عنوان
        title_label = ttk.Label(
            main_frame,
            text=get_text(self.language, "edit_user").format(self.username),
            font=("Segoe UI", 14, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        # اطلاعات کاربر
        if self.user_details:
            username, role, created_at, last_login, is_active = self.user_details
            
            info_frame = ttk.LabelFrame(main_frame, text=get_text(self.language, "user_info"), padding="10")
            info_frame.pack(fill="x", pady=(0, 20))
            
            ttk.Label(info_frame, text=f"{get_text(self.language, 'username')}: {username}").pack(anchor="w")
            ttk.Label(info_frame, text=f"{get_text(self.language, 'role')}: {role}").pack(anchor="w")
            ttk.Label(info_frame, text=f"{get_text(self.language, 'created_at')}: {created_at[:10]}").pack(anchor="w")
            ttk.Label(info_frame, text=f"{get_text(self.language, 'last_login')}: {last_login[:10] if last_login else '-'}").pack(anchor="w")
            ttk.Label(info_frame, text=f"{get_text(self.language, 'status')}: {'فعال' if is_active else 'غیرفعال'}").pack(anchor="w")
        
        # فرم تغییر نقش
        role_frame = ttk.LabelFrame(main_frame, text=get_text(self.language, "change_role"), padding="10")
        role_frame.pack(fill="x", pady=(0, 20))
        
        ttk.Label(role_frame, text=get_text(self.language, "select_role")).pack(anchor="w")
        # Map backend 'user' to 'guest' for UI
        ui_role = "guest" if (self.user_details and self.user_details[1] == "user") else (self.user_details[1] if self.user_details else "guest")
        self.role_var = tk.StringVar(value=ui_role)
        role_combo = ttk.Combobox(role_frame, textvariable=self.role_var, width=30, state="readonly")
        role_combo['values'] = ("guest", "admin")
        role_combo.pack(fill="x", pady=(0, 10))
        
        # دکمه تغییر نقش
        ttk.Button(
            role_frame,
            text=get_text(self.language, "change_role"),
            command=self.change_role
        ).pack(pady=(10, 0))
        
        # فرم تغییر رمز عبور
        password_frame = ttk.LabelFrame(main_frame, text=get_text(self.language, "change_password"), padding="10")
        password_frame.pack(fill="x", pady=(0, 20))
        
        ttk.Label(password_frame, text=get_text(self.language, "new_password")).pack(anchor="w")
        self.new_password_entry = ttk.Entry(password_frame, width=40, show="*", font=("Segoe UI", 10))
        self.new_password_entry.pack(fill="x", pady=(0, 10))
        
        ttk.Label(password_frame, text=get_text(self.language, "confirm_new_password")).pack(anchor="w")
        confirm_frame = ttk.Frame(password_frame)
        confirm_frame.pack(fill="x", pady=(0, 10))
        self.confirm_password_entry = ttk.Entry(confirm_frame, width=30, show="*", font=("Segoe UI", 10))
        self.confirm_password_entry.pack(side="left", fill="x", expand=True)
        ttk.Button(confirm_frame, text=get_text(self.language, "change_password"), command=self.change_password).pack(side="left", padx=(8,0))
        
        # دکمه‌های وضعیت
        status_frame = ttk.LabelFrame(main_frame, text=get_text(self.language, "user_status"), padding="10")
        status_frame.pack(fill="x", pady=(0, 20))
        
        ttk.Button(
            status_frame,
            text=get_text(self.language, "toggle_status"),
            command=self.toggle_status
        ).pack(side="left", padx=(0, 10))
        
        ttk.Button(
            status_frame,
            text=get_text(self.language, "unlock_user"),
            command=self.unlock_user
        ).pack(side="left")
        
        # دکمه بستن
        ttk.Button(
            main_frame,
            text=get_text(self.language, "close"),
            command=self.dialog.destroy
        ).pack(pady=(20, 0))
    
    def change_role(self):
        """تغییر نقش کاربر"""
        new_role = self.role_var.get()
        
        if not new_role:
            messagebox.showerror(
                get_text(self.language, "error"),
                get_text(self.language, "select_role_first")
            )
            return
        
        # Map 'guest' to 'user' for backend compatibility
        backend_role = "user" if new_role == "guest" else new_role
        success, message = self.user_manager.update_user_role(self.username, backend_role)
        if success:
            messagebox.showinfo(get_text(self.language, "success"), message)
            self.dialog.destroy()
            self.callback()
        else:
            messagebox.showerror(get_text(self.language, "error"), message)
    
    def change_password(self):
        """تغییر رمز عبور"""
        new_password = self.new_password_entry.get()
        confirm_password = self.confirm_password_entry.get()
        
        if not new_password:
            messagebox.showerror(
                get_text(self.language, "error"),
                get_text(self.language, "enter_new_password")
            )
            return
        
        if new_password != confirm_password:
            messagebox.showerror(
                get_text(self.language, "error"),
                get_text(self.language, "passwords_not_match")
            )
            return
        
        success, message = self.user_manager.update_user_password(self.username, new_password)
        if success:
            messagebox.showinfo(get_text(self.language, "success"), message)
            self.new_password_entry.delete(0, tk.END)
            self.confirm_password_entry.delete(0, tk.END)
        else:
            messagebox.showerror(get_text(self.language, "error"), message)
    
    def toggle_status(self):
        """تغییر وضعیت کاربر"""
        success, message = self.user_manager.toggle_user_status(self.username)
        if success:
            messagebox.showinfo(get_text(self.language, "success"), message)
            self.dialog.destroy()
            self.callback()
        else:
            messagebox.showerror(get_text(self.language, "error"), message)
    
    def unlock_user(self):
        """باز کردن قفل کاربر"""
        success, message = self.user_manager.unlock_user(self.username)
        if success:
            messagebox.showinfo(get_text(self.language, "success"), message)
        else:
            messagebox.showerror(get_text(self.language, "error"), message)

def show_user_management_dialog(parent, db_name: str, security_manager, language: str = "en"):
    """نمایش دیالوگ مدیریت کاربران"""
    UserManagementDialog(parent, db_name, security_manager, language) 