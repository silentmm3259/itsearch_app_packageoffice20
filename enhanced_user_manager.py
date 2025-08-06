import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
import logging
import hashlib
import secrets
from datetime import datetime
from typing import List, Tuple, Optional, Dict, Any
from enum import Enum
from loggerx import log_and_show

class UserRole(Enum):
    ROOT = "ROOT"
    ADMIN = "ADMIN"
    GUEST = "GUEST"

class EnhancedUserManager:
    def __init__(self, db_path: str, language: str = "fa"):
        self.db_path = db_path
        self.language = language
        self.logger = logging.getLogger("enhanced_user_manager")
        self._create_tables()
    def _create_tables(self):
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS secure_users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    salt TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'GUEST',
                    is_active INTEGER DEFAULT 1,
                    password_changed INTEGER DEFAULT 0,
                    failed_attempts INTEGER DEFAULT 0,
                    locked_until TIMESTAMP NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_login TIMESTAMP NULL,
                    created_by TEXT DEFAULT 'system'
                )
            """)
            conn.commit()
            conn.close()
        except Exception as e:
            self.logger.error(f"Error creating tables: {e}")
            raise
    def _hash_password(self, password: str, salt: str) -> str:
        return hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000).hex()
    def _verify_password(self, password: str, stored_hash: str, salt: str) -> bool:
        computed_hash = self._hash_password(password, salt)
        return secrets.compare_digest(computed_hash, stored_hash)
    def get_all_users(self) -> List[Dict[str, Any]]:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT username, role, is_active, created_at, last_login
                FROM secure_users ORDER BY username
            """)
            users = []
            for row in cursor.fetchall():
                users.append({
                    'username': row[0],
                    'role': row[1],
                    'is_active': row[2],
                    'created_at': row[3],
                    'last_login': row[4]
                })
            conn.close()
            return users
        except Exception as e:
            self.logger.error(f"Error getting users: {e}")
            return []
    def create_user(self, username: str, password: str, role: str, created_by: str = "system") -> Tuple[bool, str]:
        try:
            if username.upper() == "ROOT":
                return False, "کاربر ROOT نمی‌تواند ایجاد شود"
            if role not in [r.value for r in UserRole]:
                return False, "نقش نامعتبر است"
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM secure_users WHERE username = ?", (username,))
            if cursor.fetchone()[0] > 0:
                conn.close()
                return False, "کاربر با این نام کاربری قبلاً وجود دارد"
            salt = secrets.token_hex(16)
            password_hash = self._hash_password(password, salt)
            cursor.execute("""
                INSERT INTO secure_users (username, password_hash, salt, role, is_active, created_by)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (username, password_hash, salt, role, 1, created_by))
            conn.commit()
            conn.close()
            self.logger.info(f"User {username} created by {created_by}")
            return True, "کاربر با موفقیت ایجاد شد"
        except Exception as e:
            self.logger.error(f"Error creating user: {e}")
            return False, f"خطا در ایجاد کاربر: {str(e)}"
    def update_user_role(self, username: str, new_role: str, changed_by: str = "system") -> Tuple[bool, str]:
        try:
            if username.upper() == "ROOT":
                return False, "نقش کاربر ROOT نمی‌تواند تغییر کند"
            if new_role not in [r.value for r in UserRole]:
                return False, "نقش نامعتبر است"
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("UPDATE secure_users SET role = ? WHERE username = ?", (new_role, username))
            if cursor.rowcount == 0:
                conn.close()
                return False, "کاربر یافت نشد"
            conn.commit()
            conn.close()
            self.logger.info(f"Role of user {username} changed to {new_role} by {changed_by}")
            return True, "نقش کاربر با موفقیت تغییر یافت"
        except Exception as e:
            self.logger.error(f"Error updating user role: {e}")
            return False, f"خطا در تغییر نقش: {str(e)}"
    def change_user_password(self, username: str, new_password: str, changed_by: str = "system") -> Tuple[bool, str]:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            salt = secrets.token_hex(16)
            password_hash = self._hash_password(new_password, salt)
            cursor.execute("""
                UPDATE secure_users 
                SET password_hash = ?, salt = ?, password_changed = 1
                WHERE username = ?
            """, (password_hash, salt, username))
            if cursor.rowcount == 0:
                conn.close()
                return False, "کاربر یافت نشد"
            conn.commit()
            conn.close()
            self.logger.info(f"Password changed for user {username} by {changed_by}")
            return True, "رمز عبور با موفقیت تغییر یافت"
        except Exception as e:
            self.logger.error(f"Error changing password: {e}")
            return False, f"خطا در تغییر رمز عبور: {str(e)}"
    def delete_user(self, username: str, deleted_by: str = "system") -> Tuple[bool, str]:
        try:
            if username.upper() == "ROOT":
                return False, "کاربر ROOT نمی‌تواند حذف شود"
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM secure_users WHERE username = ?", (username,))
            if cursor.rowcount == 0:
                conn.close()
                return False, "کاربر یافت نشد"
            conn.commit()
            conn.close()
            self.logger.info(f"User {username} deleted by {deleted_by}")
            return True, "کاربر با موفقیت حذف شد"
        except Exception as e:
            self.logger.error(f"Error deleting user: {e}")
            return False, f"خطا در حذف کاربر: {str(e)}"
    def toggle_user_status(self, username: str, is_active: bool, changed_by: str = "system") -> Tuple[bool, str]:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE secure_users SET is_active = ? WHERE username = ?",
                (1 if is_active else 0, username)
            )
            conn.commit()
            conn.close()
            status = "فعال" if is_active else "غیرفعال"
            self.logger.info(f"User {username} status changed to {status} by {changed_by}")
            return True, f"وضعیت کاربر {username} با موفقیت به {status} تغییر یافت"
        except Exception as e:
            self.logger.error(f"Error toggling user status: {e}")
            return False, f"خطا در تغییر وضعیت کاربر: {str(e)}"
            
    def change_password(self, username: str, new_password: str, changed_by: str = "system") -> Tuple[bool, str]:
        """
        Change a user's password
        
        Args:
            username: Username to change password for
            new_password: New password
            changed_by: Username of the admin making the change
            
        Returns:
            Tuple of (success, message)
        """
        try:
            if not new_password:
                return False, "رمز عبور نمی‌تواند خالی باشد"
                
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Generate new salt and hash
            salt = secrets.token_hex(16)
            password_hash = self._hash_password(new_password, salt)
            
            # Update password in database
            cursor.execute(
                """
                UPDATE secure_users 
                SET password_hash = ?, salt = ?, password_changed = 1
                WHERE username = ?
                """,
                (password_hash, salt, username)
            )
            
            conn.commit()
            conn.close()
            
            self.logger.info(f"Password changed for user {username} by {changed_by}")
            return True, "رمز عبور با موفقیت تغییر یافت"
            
        except Exception as e:
            self.logger.error(f"Error changing password: {e}")
            return False, f"خطا در تغییر رمز عبور: {str(e)}"
    def authenticate_user(self, username: str, password: str) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("""
                SELECT username, password_hash, salt, role, is_active
                FROM secure_users WHERE username = ?
            """, (username,))
            result = cursor.fetchone()
            conn.close()
            if not result:
                return False, "نام کاربری یا رمز عبور اشتباه است", None
            stored_username, stored_hash, salt, role, is_active = result
            if not is_active:
                return False, "حساب کاربری غیرفعال است", None
            if not self._verify_password(password, stored_hash, salt):
                return False, "نام کاربری یا رمز عبور اشتباه است", None
            user_info = {
                'username': stored_username,
                'role': role,
                'is_active': is_active
            }
            return True, "ورود موفقیت‌آمیز", user_info
        except Exception as e:
            self.logger.error(f"Authentication error: {e}")
            return False, f"خطا در احراز هویت: {str(e)}", None

class EnhancedUserManagementFrame(tk.Frame):
    def __init__(self, parent, user_manager: EnhancedUserManager, current_user: str, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        self.user_manager = user_manager
        self.current_user = current_user
        self.selected_user = None
        self.setup_ui()
        self.refresh_user_list()
        
    def setup_ui(self):
        # Main container
        main_container = ttk.Frame(self)
        main_container.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Sidebar Frame
        sidebar_frame = ttk.LabelFrame(main_container, text="منوی مدیریت کاربران", padding=10)
        sidebar_frame.pack(side="right", fill="y", padx=(0, 10), pady=5)
        
        # Title in sidebar
        title_label = ttk.Label(sidebar_frame, text="مدیریت کاربران", font=("Vazirmatn", 14, "bold"))
        title_label.pack(pady=(0, 20))
        
        # Configure button style
        style = ttk.Style()
        style.configure('Sidebar.TButton', 
                      font=('Tahoma', 10, 'bold'),
                      padding=5,
                      width=25)
        
        # Buttons in sidebar
        button_style = {"style": "Sidebar.TButton"}
        
        ttk.Button(sidebar_frame, text="➕ ایجاد کاربر جدید", 
                  command=self.show_create_user_dialog, **button_style).pack(fill="x", pady=5)
        
        ttk.Button(sidebar_frame, text="✏️ ویرایش کاربر انتخاب شده", 
                  command=self.show_edit_user_dialog, **button_style).pack(fill="x", pady=5)
        
        ttk.Button(sidebar_frame, text="🔑 تغییر رمز کاربر",
                  command=self.show_change_password_dialog, **button_style).pack(fill="x", pady=5)
        
        ttk.Button(sidebar_frame, text="🗑️ حذف کاربر انتخاب شده", 
                  command=self.delete_selected_user, **button_style).pack(fill="x", pady=5)
        
        ttk.Separator(sidebar_frame, orient='horizontal').pack(fill='x', pady=10)
        
        ttk.Button(sidebar_frame, text="🔄 به‌روزرسانی لیست", 
                  command=self.refresh_user_list, **button_style).pack(fill="x", pady=5)
        
        # Main content area
        content_frame = ttk.Frame(main_container)
        content_frame.pack(side="left", fill="both", expand=True)
        
        # Create user table in the main content area
        self.create_user_table(content_frame)
    def create_user_table(self, parent):
        # Table container with border
        table_container = ttk.LabelFrame(parent, text="لیست کاربران", padding=10)
        table_container.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Configure style for the treeview
        style = ttk.Style()
        style.configure("Treeview", 
                      font=('Tahoma', 9), 
                      rowheight=25,
                      fieldbackground="#ffffff")
        style.configure("Treeview.Heading", 
                      font=('Tahoma', 9, 'bold'))
        
        # Create Treeview with scrollbars
        columns = ("نام کاربری", "نقش", "وضعیت", "تاریخ ایجاد", "آخرین ورود")
        
        # Frame for Treeview and scrollbars
        tree_frame = ttk.Frame(table_container)
        tree_frame.pack(fill="both", expand=True)
        
        # Vertical Scrollbar
        y_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical")
        y_scrollbar.pack(side="left", fill="y")
        
        # Horizontal Scrollbar
        x_scrollbar = ttk.Scrollbar(tree_frame, orient="horizontal")
        x_scrollbar.pack(side="bottom", fill="x")
        
        # Create Treeview
        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=15,
            yscrollcommand=y_scrollbar.set,
            xscrollcommand=x_scrollbar.set,
            selectmode="browse"
        )
        
        # Configure scrollbars
        y_scrollbar.config(command=self.tree.yview)
        x_scrollbar.config(command=self.tree.xview)
        
        # Configure columns
        column_widths = {
            "نام کاربری": 150,
            "نقش": 100,
            "وضعیت": 80,
            "تاریخ ایجاد": 150,
            "آخرین ورود": 150
        }
        
        for col in columns:
            self.tree.heading(col, text=col, anchor="center")
            self.tree.column(col, width=column_widths.get(col, 120), anchor="center", stretch=tk.YES)
        
        # Pack the treeview
        self.tree.pack(side="right", fill="both", expand=True)
        
        # Add tag for alternating row colors
        self.tree.tag_configure('oddrow', background='#f0f0f0')
        self.tree.tag_configure('evenrow', background='#ffffff')
        
        # Bind selection event
        self.tree.bind("<<TreeviewSelect>>", self.on_user_select)
    def refresh_user_list(self):
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Get users from database
        users = self.user_manager.get_all_users()
        
        # Add users to the treeview with alternating row colors
        for i, user in enumerate(users):
            status_text = "فعال" if user['is_active'] else "غیرفعال"
            status_icon = "✅" if user['is_active'] else "❌"
            
            role_text = {
                'ROOT': 'مدیر کل 👑',
                'ADMIN': 'مدیر 🔧',
                'GUEST': 'مهمان 👤'
            }.get(user['role'], user['role'])
            
            # Format dates
            created_at = user['created_at'][:19] if user['created_at'] else "نامشخص"
            last_login = user['last_login'][:19] if user['last_login'] else "هرگز"
            
            # Insert with alternating row colors
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            
            self.tree.insert(
                "", 
                "end", 
                values=(
                    f"{user['username']}",
                    role_text,
                    f"{status_icon} {status_text}",
                    created_at,
                    last_login
                ),
                tags=(tag,)
            )
        
        # Set fixed column widths
        column_widths = {
            "نام کاربری": 150,
            "نقش": 120,
            "وضعیت": 100,
            "تاریخ ایجاد": 150,
            "آخرین ورود": 150
        }
        
        # Apply column widths
        for col in self.tree["columns"]:
            self.tree.column(col, width=column_widths.get(col, 120), stretch=tk.NO)
    def on_user_select(self, event):
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            self.selected_user = item['values'][0]
        else:
            self.selected_user = None
    def show_create_user_dialog(self):
        self._show_user_dialog(create=True)
    def show_edit_user_dialog(self):
        if not hasattr(self, 'selected_user') or not self.selected_user:
            log_and_show("لطفاً یک کاربر را انت��اب کنید", level="warning", show_type='warning')
            return
        self._show_user_dialog(create=False)
    def show_change_password_dialog(self):
        """Show dialog to change user password"""
        if not hasattr(self, 'selected_user') or not self.selected_user:
            messagebox.showwarning("هشدار", "لطفاً یک کاربر را انتخاب کنید")
            return
            
        dialog = tk.Toplevel(self)
        dialog.title(f"تغییر رمز کاربر: {self.selected_user}")
        dialog.geometry("400x200")
        dialog.resizable(False, False)
        
        # Center the dialog
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')
        
        # Configure grid
        dialog.columnconfigure(1, weight=1)
        
        # Password entry
        ttk.Label(dialog, text="رمز عبور جدید:", font=('Tahoma', 9)).grid(row=0, column=0, padx=5, pady=10, sticky='e')
        password_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=password_var, show='*', font=('Tahoma', 9)).grid(
            row=0, column=1, padx=5, pady=10, sticky='ew')
            
        # Confirm password entry
        ttk.Label(dialog, text="تکرار رمز عبور:", font=('Tahoma', 9)).grid(row=1, column=0, padx=5, pady=10, sticky='e')
        confirm_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=confirm_var, show='*', font=('Tahoma', 9)).grid(
            row=1, column=1, padx=5, pady=10, sticky='ew')
        
        # Buttons frame
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=2, column=0, columnspan=2, pady=15)
        
        def on_confirm():
            password = password_var.get()
            confirm = confirm_var.get()
            
            if not password:
                messagebox.showerror("خطا", "لطفاً رمز عبور را وارد کنید")
                return
                
            if password != confirm:
                messagebox.showerror("خطا", "رمزهای عبور مطابقت ندارند")
                return
                
            success, message = self.user_manager.change_password(
                self.selected_user, 
                password, 
                self.current_user
            )
            
            if success:
                messagebox.showinfo("موفقیت", message)
                dialog.destroy()
            else:
                messagebox.showerror("خطا", message)
        
        # Action buttons
        ttk.Button(
            button_frame, 
            text="تأیید", 
            command=on_confirm,
            style='Accent.TButton'
        ).pack(side='right', padx=5)
        
        ttk.Button(
            button_frame, 
            text="انصراف", 
            command=dialog.destroy
        ).pack(side='left', padx=5)
        
        # Make dialog modal
        dialog.transient(self)
        dialog.grab_set()
        self.wait_window(dialog)
        
    def delete_selected_user(self):
        if not hasattr(self, 'selected_user') or not self.selected_user:
            log_and_show("لطفاً یک کاربر را انتخاب کنید", level="warning", show_type='warning')
            return
        if self.selected_user.upper() == "ROOT":
            log_and_show("کاربر ROOT نمی‌تواند حذف شود", level="error", show_type='error')
            return
        if messagebox.askyesno("تأیید", f"آیا از حذف کاربر '{self.selected_user}' اطمینان دارید؟"):
            success, message = self.user_manager.delete_user(self.selected_user, self.current_user)
            if success:
                log_and_show(message, level="info", show_type='info')
                self.refresh_user_list()
            else:
                log_and_show(message, level="error", show_type='error')
    def _show_user_dialog(self, create=True):
        dialog = tk.Toplevel(self)
        dialog.title("ایجاد کاربر جدید" if create else f"ویرایش کاربر: {self.selected_user}")
        dialog.geometry("400x350")
        dialog.resizable(False, False)
        
        # Center the dialog
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')
        
        # Configure grid
        dialog.columnconfigure(0, weight=1)
        dialog.columnconfigure(1, weight=2)
        
        # Variables
        username_var = tk.StringVar()
        password_var = tk.StringVar()
        role_var = tk.StringVar(value='GUEST')
        is_active_var = tk.BooleanVar(value=True)
        
        # If editing, load user data
        if not create:
            username_var.set(self.selected_user)
            # Here you would load the existing user data
            # For now, we'll just disable the username field
            
        # Username
        ttk.Label(dialog, text="نام کاربری:", font=('Tahoma', 9)).grid(row=0, column=0, padx=5, pady=5, sticky='e')
        if create:
            ttk.Entry(dialog, textvariable=username_var, font=('Tahoma', 9)).grid(row=0, column=1, padx=5, pady=5, sticky='ew')
        else:
            ttk.Label(dialog, textvariable=username_var, font=('Tahoma', 9)).grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        # Password (only for new users)
        if create:
            ttk.Label(dialog, text="رمز عبور:", font=('Tahoma', 9)).grid(row=1, column=0, padx=5, pady=5, sticky='e')
            ttk.Entry(dialog, textvariable=password_var, show='*', font=('Tahoma', 9)).grid(row=1, column=1, padx=5, pady=5, sticky='ew')
        
        # Role dropdown
        ttk.Label(dialog, text="نقش:", font=('Tahoma', 9)).grid(row=2, column=0, padx=5, pady=5, sticky='e')
        role_combobox = ttk.Combobox(
            dialog, 
            textvariable=role_var, 
            values=['ROOT', 'ADMIN', 'GUEST'],
            state='readonly',
            font=('Tahoma', 9),
            height=5
        )
        role_combobox.grid(row=2, column=1, padx=5, pady=5, sticky='ew')
        
        # Active status
        ttk.Checkbutton(
            dialog, 
            text="کاربر فعال باشد", 
            variable=is_active_var,
            style='TCheckbutton',
            onvalue=True, 
            offvalue=False
        ).grid(row=3, column=0, columnspan=2, pady=10)
        
        # Buttons frame
        button_frame = ttk.Frame(dialog)
        button_frame.grid(row=4, column=0, columnspan=2, pady=15)
        
        def on_confirm():
            username = username_var.get().strip()
            password = password_var.get()
            role = role_var.get()
            
            if not username:
                messagebox.showerror("خطا", "لطفاً نام کاربری را وارد کنید.")
                return
                
            if create and not password:
                messagebox.showerror("خطا", "لطفاً رمز عبور را وارد کنید.")
                return
            
            if create:
                success, message = self.user_manager.create_user(
                    username, 
                    password, 
                    role, 
                    self.current_user
                )
            else:
                # Update user role
                success, message = self.user_manager.update_user_role(
                    username, 
                    role, 
                    self.current_user
                )
                
                # Update active status if needed
                if success:
                    success, message = self.user_manager.toggle_user_status(
                        username, 
                        is_active_var.get(), 
                        self.current_user
                    )
            
            if success:
                messagebox.showinfo("موفقیت", message)
                self.refresh_user_list()
                dialog.destroy()
            else:
                messagebox.showerror("خطا", message)
        
        # Action buttons
        ttk.Button(
            button_frame, 
            text="تأیید", 
            command=on_confirm,
            style='Accent.TButton'
        ).pack(side='right', padx=5)
        
        ttk.Button(
            button_frame, 
            text="انصراف", 
            command=dialog.destroy
        ).pack(side='left', padx=5)
        
        # Configure styles
        style = ttk.Style()
        style.configure('Accent.TButton', font=('Tahoma', 9, 'bold'))
        
        # Make dialog modal
        dialog.transient(self)
        dialog.grab_set()
        self.wait_window(dialog)

def show_enhanced_user_management_frame(parent, db_path: str, current_user: str):
    user_manager = EnhancedUserManager(db_path)
    frame = EnhancedUserManagementFrame(parent, user_manager, current_user)
    frame.pack(fill="both", expand=True)
    return frame
