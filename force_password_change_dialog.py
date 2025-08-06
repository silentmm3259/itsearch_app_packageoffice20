#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Force Password Change Dialog
دیالوگ تغییر رمز عبور اجباری
"""

import tkinter as tk
from tkinter import ttk, messagebox
from lang import get_text
import logging

class ForcePasswordChangeDialog:
    def __init__(self, parent, username: str, security_manager, language: str = "en"):
        self.parent = parent
        self.username = username
        self.security_manager = security_manager
        self.language = language
        
        # ایجاد پنجره
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(get_text(language, "force_password_change_title"))
        self.dialog.geometry("500x600")
        self.dialog.resizable(False, False)
        
        # مرکز قرار دادن پنجره
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # جلوگیری از بستن پنجره
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        self.setup_ui()
    
    def setup_ui(self):
        """راه‌اندازی رابط کاربری"""
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill="both", expand=True)
        
        # عنوان
        title_label = ttk.Label(
            main_frame,
            text=get_text(self.language, "force_password_change_title"),
            font=("Segoe UI", 16, "bold"),
            foreground="#D32F2F"
        )
        title_label.pack(pady=(0, 20))
        
        # پیام توضیحی
        message_label = ttk.Label(
            main_frame,
            text=get_text(self.language, "force_password_change_message").format(self.username),
            font=("Segoe UI", 11),
            wraplength=450,
            justify="center"
        )
        message_label.pack(pady=(0, 30))
        
        # بخش شرایط رمز عبور
        requirements_frame = ttk.LabelFrame(
            main_frame, 
            text=get_text(self.language, "password_requirements_title"),
            padding="15"
        )
        requirements_frame.pack(fill="x", pady=(0, 20))
        
        # شرایط رمز عبور
        requirements = [
            ("🔢", get_text(self.language, "password_min_length")),
            ("📝", get_text(self.language, "password_lowercase")),
            ("📝", get_text(self.language, "password_uppercase")),
            ("🔢", get_text(self.language, "password_number")),
        ]
        
        for icon, requirement in requirements:
            req_label = ttk.Label(
                requirements_frame,
                text=f"{icon} {requirement}",
                font=("Segoe UI", 10)
            )
            req_label.pack(anchor="w", pady=2)
        
        # فرم رمز عبور
        password_frame = ttk.LabelFrame(
            main_frame,
            text=get_text(self.language, "new_password_section"),
            padding="15"
        )
        password_frame.pack(fill="x", pady=(0, 20))
        
        # رمز عبور جدید
        ttk.Label(
            password_frame,
            text=get_text(self.language, "new_password"),
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.new_password_entry = ttk.Entry(
            password_frame,
            width=50,
            show="*",
            font=("Segoe UI", 11)
        )
        self.new_password_entry.pack(fill="x", pady=(0, 15))
        
        # تأیید رمز عبور
        ttk.Label(
            password_frame,
            text=get_text(self.language, "confirm_new_password"),
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", pady=(0, 5))
        
        self.confirm_password_entry = ttk.Entry(
            password_frame,
            width=50,
            show="*",
            font=("Segoe UI", 11)
        )
        self.confirm_password_entry.pack(fill="x", pady=(0, 15))
        
        # نمایش قدرت رمز عبور
        self.strength_label = ttk.Label(
            password_frame,
            text="",
            font=("Segoe UI", 9)
        )
        self.strength_label.pack(anchor="w", pady=(0, 10))
        
        # دکمه تغییر رمز عبور
        self.change_button = ttk.Button(
            password_frame,
            text=get_text(self.language, "change_password"),
            command=self.change_password,
            style="Accent.TButton"
        )
        self.change_button.pack(pady=(10, 0))
        
        # پیام وضعیت
        self.status_label = ttk.Label(
            main_frame,
            text="",
            font=("Segoe UI", 10),
            wraplength=450
        )
        self.status_label.pack(pady=(20, 0))
        
        # اتصال رویدادها
        self.new_password_entry.bind('<KeyRelease>', self.on_password_change)
        self.confirm_password_entry.bind('<KeyRelease>', self.on_password_change)
        self.new_password_entry.bind('<Return>', lambda e: self.change_password())
        self.confirm_password_entry.bind('<Return>', lambda e: self.change_password())
        
        # فوکوس روی فیلد رمز عبور
        self.new_password_entry.focus()
    
    def on_password_change(self, event=None):
        """بررسی تغییرات رمز عبور"""
        password = self.new_password_entry.get()
        confirm = self.confirm_password_entry.get()
        
        # بررسی قدرت رمز عبور
        if password:
            is_strong, message = self.security_manager.validate_password_strength(password)
            if is_strong:
                self.strength_label.config(text="✅ " + message, foreground="green")
            else:
                self.strength_label.config(text="❌ " + message, foreground="red")
        else:
            self.strength_label.config(text="", foreground="black")
        
        # بررسی تطابق رمز عبور
        if password and confirm:
            if password == confirm:
                self.status_label.config(text="✅ " + get_text(self.language, "passwords_match"), foreground="green")
            else:
                self.status_label.config(text="❌ " + get_text(self.language, "passwords_not_match"), foreground="red")
        else:
            self.status_label.config(text="", foreground="black")
    
    def change_password(self):
        """تغییر رمز عبور"""
        new_password = self.new_password_entry.get()
        confirm_password = self.confirm_password_entry.get()
        
        # اعتبارسنجی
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
        
        # اعتبارسنجی قدرت رمز عبور
        is_strong, message = self.security_manager.validate_password_strength(new_password)
        if not is_strong:
            messagebox.showerror(
                get_text(self.language, "error"),
                message
            )
            return
        
        # تغییر رمز عبور
        success, message = self.security_manager.update_password_and_mark_changed(
            self.username, new_password
        )
        
        if success:
            messagebox.showinfo(
                get_text(self.language, "success"),
                get_text(self.language, "password_changed_success")
            )
            self.dialog.destroy()
        else:
            messagebox.showerror(
                get_text(self.language, "error"),
                message
            )
    
    def on_closing(self):
        """جلوگیری از بستن پنجره"""
        messagebox.showwarning(
            get_text(self.language, "warning"),
            get_text(self.language, "must_change_password")
        )

def show_force_password_change_dialog(parent, username: str, security_manager, language: str = "en"):
    """نمایش دیالوگ تغییر رمز عبور اجباری"""
    dialog = ForcePasswordChangeDialog(parent, username, security_manager, language)
    return dialog 