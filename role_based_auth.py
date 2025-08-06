#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Role-Based Authentication System

سیستم احراز هویت بر اساس نقش با کنترل دسترسی
"""

import tkinter as tk
from tkinter import ttk, messagebox
import logging
from typing import Dict, List, Optional, Callable
from enum import Enum

class UserRole(Enum):
    """نقش‌های کاربری"""
    ROOT = "ROOT"
    ADMIN = "ADMIN"
    GUEST = "GUEST"

class MenuPermission:
    """دسترسی‌های منو"""
    
    # دسترسی‌های ROOT (تمام دسترسی‌ها)
    ROOT_PERMISSIONS = {
        "room_entry": True,
        "room_view": True,
        "dc_entry": True,
        "ip_reservation": True,
        "ip_range_entry": True,
        "user_management": True,
        "database_backup": True,
        "database_restore": True,
        "ui_adjuster": True,
        "language_change": True,
        "logout": True,
        "search_all": True,
        "export_pdf": True,
        "delete_data": True,
        "system_settings": True
    }
    
    # دسترسی‌های ADMIN
    ADMIN_PERMISSIONS = {
        "room_entry": True,
        "room_view": True,
        "dc_entry": True,
        "ip_reservation": True,
        "ip_range_entry": True,
        "user_management": False,  # ADMIN نمی‌تواند کاربران را مدیریت کند
        "database_backup": True,
        "database_restore": False,  # ADMIN نمی‌تواند دیتابیس را بازگردانی کند
        "ui_adjuster": False,
        "language_change": True,
        "logout": True,
        "search_all": True,
        "export_pdf": True,
        "delete_data": False,  # ADMIN نمی‌تواند داده‌ها را حذف کند
        "system_settings": False
    }
    
    # دسترسی‌های GUEST (فقط جستجو)
    GUEST_PERMISSIONS = {
        "room_entry": False,
        "room_view": True,  # فقط مشاهده
        "dc_entry": False,
        "ip_reservation": False,
        "ip_range_entry": False,
        "user_management": False,
        "database_backup": False,
        "database_restore": False,
        "ui_adjuster": False,
        "language_change": True,
        "logout": True,
        "search_all": True,
        "export_pdf": True,  # می‌تواند نتایج را export کند
        "delete_data": False,
        "system_settings": False
    }
    
    @classmethod
    def get_permissions(cls, role: str) -> Dict[str, bool]:
        """دریافت دسترسی‌های یک نقش"""
        role = role.upper()
        if role == UserRole.ROOT.value:
            return cls.ROOT_PERMISSIONS.copy()
        elif role == UserRole.ADMIN.value:
            return cls.ADMIN_PERMISSIONS.copy()
        elif role == UserRole.GUEST.value:
            return cls.GUEST_PERMISSIONS.copy()
        else:
            # پیش‌فرض GUEST برای نقش‌های نامعتبر
            return cls.GUEST_PERMISSIONS.copy()
    
    @classmethod
    def has_permission(cls, role: str, permission: str) -> bool:
        """بررسی دسترسی"""
        permissions = cls.get_permissions(role)
        return permissions.get(permission, False)

class RoleBasedAuth:
    """سیستم احراز هویت بر اساس نقش"""
    
    def __init__(self, user_manager):
        self.user_manager = user_manager
        self.current_user = None
        self.current_role = None
        self.logger = logging.getLogger("role_based_auth")
    
    def login(self, username: str, password: str) -> tuple[bool, str, Optional[Dict]]:
        """ورود کاربر"""
        try:
            success, message, user_info = self.user_manager.authenticate_user(username, password)
            
            if success and user_info:
                self.current_user = user_info['username']
                self.current_role = user_info['role']
                
                self.logger.info(f"User {username} logged in with role {self.current_role}")
                return True, "ورود موفقیت‌آمیز", user_info
            else:
                return False, message, None
                
        except Exception as e:
            self.logger.error(f"Login error: {e}")
            return False, f"خطا در ورود: {str(e)}", None
    
    def logout(self):
        """خروج کاربر"""
        if self.current_user:
            self.logger.info(f"User {self.current_user} logged out")
        
        self.current_user = None
        self.current_role = None
    
    def has_permission(self, permission: str) -> bool:
        """بررسی دسترسی کاربر فعلی"""
        if not self.current_role:
            return False
        
        return MenuPermission.has_permission(self.current_role, permission)
    
    def get_available_menus(self) -> List[Dict]:
        """دریافت منوهای قابل دسترس برای کاربر فعلی"""
        if not self.current_role:
            return []
        
        permissions = MenuPermission.get_permissions(self.current_role)
        
        # تعریف منوها
        all_menus = [
            {
                "id": "room_entry",
                "title": "ورود اطلاعات اتاق",
                "icon": "🏠",
                "description": "افزودن یا ویرایش اطلاعات اتاق‌ها"
            },
            {
                "id": "room_view",
                "title": "مشاهده و جستجوی اتاق‌ها",
                "icon": "🔍",
                "description": "جستجو و مشاهده اطلاعات اتاق‌ها"
            },
            {
                "id": "dc_entry",
                "title": "ورود اطلاعات دیتاسنتر",
                "icon": "🏢",
                "description": "مدیریت اطلاعات دیتاسنتر"
            },
            {
                "id": "ip_reservation",
                "title": "رزرو IP",
                "icon": "🌐",
                "description": "رزرو آدرس‌های IP"
            },
            {
                "id": "ip_range_entry",
                "title": "ورود محدوده IP",
                "icon": "📡",
                "description": "تعریف محدوده‌های IP"
            },
            {
                "id": "user_management",
                "title": "مدیریت کاربران",
                "icon": "👥",
                "description": "مدیریت کاربران سیستم"
            },
            {
                "id": "database_backup",
                "title": "پشتیبان‌گیری از دیتابیس",
                "icon": "💾",
                "description": "ایجاد نسخه پشتیبان از دیتابیس"
            },
            {
                "id": "database_restore",
                "title": "بازگردانی دیتابیس",
                "icon": "🔄",
                "description": "بازگردانی دیتابیس از نسخه پشتیبان"
            },
            {
                "id": "ui_adjuster",
                "title": "تنظیمات رابط کاربری",
                "icon": "⚙️",
                "description": "تنظیم ظاهر برنامه"
            },
            {
                "id": "language_change",
                "title": "تغییر زبان",
                "icon": "🌍",
                "description": "تغییر زبان برنامه"
            },
            {
                "id": "logout",
                "title": "خروج",
                "icon": "🚪",
                "description": "خروج از برنامه"
            }
        ]
        
        # فیلتر کردن منوها بر اساس دسترسی
        available_menus = []
        for menu in all_menus:
            if permissions.get(menu["id"], False):
                available_menus.append(menu)
        
        return available_menus
    
    def get_user_info(self) -> Dict:
        """دریافت اطلاعات کاربر فعلی"""
        return {
            "username": self.current_user,
            "role": self.current_role,
            "role_display": {
                "ROOT": "مدیر کل",
                "ADMIN": "مدیر",
                "GUEST": "مهمان"
            }.get(self.current_role, self.current_role)
        }

class RoleBasedMainMenu:
    """منوی اصلی بر اساس نقش"""
    
    def __init__(self, parent, auth_system: RoleBasedAuth, menu_callbacks: Dict[str, Callable]):
        self.parent = parent
        self.auth_system = auth_system
        self.menu_callbacks = menu_callbacks
        self.logger = logging.getLogger("role_based_menu")
    
    def show_menu(self):
        """نمایش منوی اصلی بر اساس نقش کاربر"""
        try:
            # پاک کردن محتوای قبلی
            for widget in self.parent.winfo_children():
                widget.destroy()
            
            # دریافت اطلاعات کاربر
            user_info = self.auth_system.get_user_info()
            
            # Frame اصلی
            main_frame = ttk.Frame(self.parent)
            main_frame.pack(fill="both", expand=True)
            
            # هدر با اطلاعات کاربر
            self.create_header(main_frame, user_info)
            
            # منوهای قابل دسترس
            available_menus = self.auth_system.get_available_menus()
            self.create_menu_buttons(main_frame, available_menus)
            
        except Exception as e:
            self.logger.error(f"Error showing menu: {e}")
            messagebox.showerror("خطا", f"خطا در نمایش منو: {str(e)}")
    
    def create_header(self, parent, user_info: Dict):
        """ایجاد هدر با اطلاعات کاربر"""
        header_frame = ttk.Frame(parent)
        header_frame.pack(fill="x", padx=20, pady=20)
        
        # اطلاعات کاربر
        user_frame = ttk.LabelFrame(header_frame, text="اطلاعات کاربر")
        user_frame.pack(fill="x")
        
        ttk.Label(user_frame, text=f"کاربر: {user_info['username']}", 
                 font=("Vazirmatn", 12, "bold")).pack(anchor="w", padx=10, pady=5)
        
        ttk.Label(user_frame, text=f"نقش: {user_info['role_display']}", 
                 font=("Vazirmatn", 10)).pack(anchor="w", padx=10, pady=5)
        
        # دکمه خروج
        ttk.Button(user_frame, text="🚪 خروج", 
                  command=self.menu_callbacks.get("logout", lambda: None)).pack(pady=10)
    
    def create_menu_buttons(self, parent, menus: List[Dict]):
        """ایجاد دکمه‌های منو"""
        menu_frame = ttk.Frame(parent)
        menu_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # عنوان
        ttk.Label(menu_frame, text="منوی اصلی", 
                 font=("Vazirmatn", 16, "bold")).pack(pady=(0, 20))
        
        # دکمه‌های منو
        for i, menu in enumerate(menus):
            if menu["id"] == "logout":
                continue  # دکمه خروج در هدر قرار دارد
            
            btn = ttk.Button(
                menu_frame,
                text=f"{menu['icon']} {menu['title']}",
                command=self.create_menu_callback(menu["id"]),
                style="Menu.TButton"
            )
            btn.pack(fill="x", pady=5, padx=20)
            
            # توضیحات
            ttk.Label(menu_frame, text=menu["description"], 
                     font=("Vazirmatn", 8), foreground="gray").pack(pady=(0, 10))
    
    def create_menu_callback(self, menu_id: str):
        """ایجاد callback برای دکمه منو"""
        def callback():
            if self.auth_system.has_permission(menu_id):
                if menu_id in self.menu_callbacks:
                    self.menu_callbacks[menu_id]()
                else:
                    messagebox.showinfo("اطلاعات", f"منوی {menu_id} در حال توسعه است")
            else:
                messagebox.showerror("خطا", "شما دسترسی به این بخش را ندارید")
        
        return callback

def create_role_based_app(parent, db_path: str, menu_callbacks: Dict[str, Callable]):
    """ایجاد برنامه با کنترل دسترسی بر اساس نقش"""
    try:
        from enhanced_user_manager import EnhancedUserManager
        
        # ایجاد سیستم‌های مورد نیاز
        user_manager = EnhancedUserManager(db_path)
        auth_system = RoleBasedAuth(user_manager)
        
        # ایجاد منوی اصلی
        main_menu = RoleBasedMainMenu(parent, auth_system, menu_callbacks)
        
        return auth_system, main_menu
        
    except Exception as e:
        logging.error(f"Error creating role-based app: {e}")
        messagebox.showerror("خطا", f"خطا در راه‌اندازی برنامه: {str(e)}")
        return None, None 