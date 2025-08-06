import tkinter as tk
from tkinter import ttk, messagebox, font as tkfont
from auth_adapter import AuthAdapter, UserRole
import logging
import os
import sys
from datetime import datetime
import platform
from functools import partial

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/menu_system.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

# Constants
MENU_FONT = ('Tahoma', 10, 'normal')
SUBMENU_FONT = ('Tahoma', 9, 'normal')
ACCENT_COLOR = '#3498db'  # Blue

class ITSearchMenu:
    def __init__(self, root, auth_system, current_user):
        self.root = root
        self.auth_system = auth_system
        self.current_user = current_user
        self.menu_callbacks = {}
        
        # Configure logging only if no handlers are configured
        self.logger = logging.getLogger('ITSearchMenu')
        
        if not self.logger.handlers:  # Only add handlers if they don't exist
            self.logger.setLevel(logging.DEBUG)
            
            # Create logs directory if it doesn't exist
            os.makedirs('logs', exist_ok=True)
            
            # File handler for logging
            file_handler = logging.FileHandler('logs/menu_system.log', encoding='utf-8')
            file_handler.setLevel(logging.DEBUG)
            
            # Console handler
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.INFO)
            
            # Create formatter and add it to the handlers
            formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
            file_handler.setFormatter(formatter)
            console_handler.setFormatter(formatter)
            
            # Add the handlers to the logger
            self.logger.addHandler(file_handler)
            self.logger.addHandler(console_handler)
        
        self.logger.info("Initializing menu system...")
        
        # Create the menubar
        self.menubar = tk.Menu(self.root, tearoff=0)
        
        # Store menu references
        self.menus = {}
        
        # Configure RTL and setup menu
        self._configure_rtl()
        self.setup_menu()
        
        # Apply the menubar to the root window
        self.root.config(menu=self.menubar)
        
        self.logger.info("Menu system initialized successfully")
        
    def _configure_rtl(self):
        """Configure RTL layout"""
        try:
            self.logger.info("Configuring RTL layout...")
            
            # Configure Tkinter RTL options
            self.root.tk_setPalette(background='#ffffff')
            self.root.option_add('*justify', 'right')
            self.root.option_add('*Text.direction', 'rtl')
            self.root.option_add('*Text.justify', 'right')
            self.root.option_add('*Label.anchor', 'e')
            self.root.option_add('*Button.anchor', 'center')
            
            # Set RTL for Windows
            if platform.system() == 'Windows':
                try:
                    from ctypes import windll
                    
                    GWL_EXSTYLE = -20
                    WS_EX_LAYOUTRTL = 0x00400000  # Right-to-left window
                    WS_EX_NOINHERITLAYOUT = 0x00100000  # Prevent children from inheriting layout
                    
                    # Get window handle
                    hwnd = windll.user32.GetParent(self.root.winfo_id())
                    
                    # Get current extended style
                    style = windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
                    
                    # Add RTL and NOINHERITLAYOUT styles
                    new_style = style | WS_EX_LAYOUTRTL | WS_EX_NOINHERITLAYOUT
                    
                    # Set the new style
                    windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, new_style)
                    
                    # Force redraw
                    self.root.update_idletasks()
                    
                    self.logger.info("Windows RTL layout configured successfully")
                    
                except Exception as e:
                    self.logger.warning(f"Could not set Windows RTL layout: {str(e)}")
                    
        except Exception as e:
            self.logger.error(f"Error configuring RTL: {str(e)}")
            # Fallback to basic RTL
            self.root.option_add('*justify', 'right')
            self.root.option_add('*Text.direction', 'rtl')

    def setup_menu(self):
        """Setup the main menu bar with all submenus"""
        try:
            # Clear existing menu items
            self.menubar.delete(0, tk.END)
            
            # File menu
            file_menu = tk.Menu(self.menubar, tearoff=0)
            self._add_menu_item(file_menu, "خروج", self.on_exit, "Alt+F4")
            self.menubar.add_cascade(label="فایل", menu=file_menu)
            
            # Edit menu
            edit_menu = tk.Menu(self.menubar, tearoff=0)
            self._add_menu_item(edit_menu, "کپی", self.copy, "Ctrl+C")
            self._add_menu_item(edit_menu, "چسباندن", self.paste, "Ctrl+V")
            self.menubar.add_cascade(label="ویرایش", menu=edit_menu)
            
            # Search menu
            search_menu = tk.Menu(self.menubar, tearoff=0)
            self._add_menu_item(search_menu, "جستجوی اتاق", self.search_room, "Ctrl+Shift+R")
            self._add_menu_item(search_menu, "جستجوی تجهیزات", self.search_equipment, "Ctrl+Shift+E")
            self._add_menu_item(search_menu, "جستجوی پورت", self.search_port, "Ctrl+Shift+P")
            self.menubar.add_cascade(label="جستجو", menu=search_menu)
            
            # Management menu (admin only)
            if self.current_user.get('is_admin'):
                manage_menu = tk.Menu(self.menubar, tearoff=0)
                self._add_menu_item(manage_menu, "مدیریت کاربران", self.manage_users, "Ctrl+Shift+U")
                self._add_menu_item(manage_menu, "مدیریت تجهیزات", self.manage_equipment, "Ctrl+Shift+D")
                self._add_menu_item(manage_menu, "مدیریت شبکه", self.manage_network, "Ctrl+Shift+N")
                self.menubar.add_cascade(label="مدیریت", menu=manage_menu)
            
            # Reports menu
            reports_menu = tk.Menu(self.menubar, tearoff=0)
            self._add_menu_item(reports_menu, "گزارش تجهیزات", self.equipment_report, "F1")
            self._add_menu_item(reports_menu, "گزارش پورت‌ها", self.ports_report, "F2")
            if self.current_user.get('is_admin'):
                self._add_menu_item(reports_menu, "گزارش کاربران", self.users_report, "F3")
            self.menubar.add_cascade(label="گزارشات", menu=reports_menu)
            
            # Settings menu
            settings_menu = tk.Menu(self.menubar, tearoff=0)
            self._add_menu_item(settings_menu, "تغییر رمز عبور", self.change_password)
            if self.current_user.get('is_admin'):
                self._add_menu_item(settings_menu, "تنظیمات سیستم", self.system_settings)
            self.menubar.add_cascade(label="تنظیمات", menu=settings_menu)
            
            # Help menu
            help_menu = tk.Menu(self.menubar, tearoff=0)
            self._add_menu_item(help_menu, "راهنمای کاربری", self.show_help, "F1")
            self._add_menu_item(help_menu, "درباره نرم‌افزار", self.about, "F2")
            self.menubar.add_cascade(label="راهنما", menu=help_menu)
            
            # Bind keyboard shortcuts
            self._bind_shortcuts()
            
            # Apply the menubar to the root window
            self.root.config(menu=self.menubar)
            
            # Force update the window to apply changes
            self.root.update_idletasks()
            
        except Exception as e:
            self.logger.error(f"Error setting up menu: {str(e)}")
            raise

    def _bind_shortcuts(self):
        """Bind keyboard shortcuts to menu commands"""
        try:
            # Common key bindings
            bindings = [
                ('<F1>', self.show_help, 'F1'),
                ('<F2>', self.about, 'F2'),
                ('<Control-c>', self.copy, 'Ctrl+C'),
                ('<Control-C>', self.copy, 'Ctrl+C'),
                ('<Control-v>', self.paste, 'Ctrl+V'),
                ('<Control-V>', self.paste, 'Ctrl+V'),
                ('<Alt-F4>', self.on_exit, 'Alt+F4'),
                ('<Alt-f4>', self.on_exit, 'Alt+F4')
            ]
            
            # Admin-only bindings
            if self.current_user.get('is_admin'):
                admin_bindings = [
                    ('<F3>', self.users_report, 'F3'),
                    ('<Control-Shift-U>', self.manage_users, 'Ctrl+Shift+U'),
                    ('<Control-Shift-D>', self.manage_equipment, 'Ctrl+Shift+D'),
                    ('<Control-Shift-N>', self.manage_network, 'Ctrl+Shift+N')
                ]
                bindings.extend(admin_bindings)
            
            # Apply all bindings
            for key, command, name in bindings:
                try:
                    self.root.bind(key, command)
                    self.logger.debug(f"Bound shortcut: {key} to {command.__name__}")
                except Exception as e:
                    self.logger.warning(f"Could not bind shortcut {name}: {str(e)}")
            
            # Bind search shortcuts
            search_bindings = [
                ('<Control-Shift-R>', self.search_room, 'Ctrl+Shift+R'),
                ('<Control-Shift-E>', self.search_equipment, 'Ctrl+Shift+E'),
                ('<Control-Shift-P>', self.search_port, 'Ctrl+Shift+P')
            ]
            
            for key, command, name in search_bindings:
                try:
                    self.root.bind(key, command)
                    self.logger.debug(f"Bound search shortcut: {key} to {command.__name__}")
                except Exception as e:
                    self.logger.warning(f"Could not bind search shortcut {name}: {str(e)}")
            
        except Exception as e:
            self.logger.error(f"Error binding shortcuts: {str(e)}")
            raise

    # Menu helper methods
    def _create_submenu(self, parent, label):
        """Create a submenu with consistent styling"""
        menu = tk.Menu(
            parent,
            tearoff=0,
            font=SUBMENU_FONT,
            activebackground=ACCENT_COLOR,
            activeforeground='white',
            bd=1,
            relief=tk.RAISED
        )
        parent.add_cascade(label=f"  {label}  ", menu=menu)  # Add some padding around labels
        return menu
    
    def _add_menu_item(self, menu, label, command=None, accelerator=None):
        """Add a menu item with optional keyboard shortcut"""
        try:
            if command is None:
                menu.add_command(label=label, font=SUBMENU_FONT)
                return
                
            # Add the menu item
            menu.add_command(
                label=label, 
                command=command,
                font=SUBMENU_FONT,
                accelerator=accelerator.replace('-', '+') if accelerator else ''
            )
            
            # Bind keyboard shortcut if provided
            if accelerator:
                try:
                    # Convert accelerator to Tkinter key format
                    key_parts = []
                    if 'Control' in accelerator or 'Ctrl' in accelerator:
                        key_parts.append('Control')
                    if 'Alt' in accelerator:
                        key_parts.append('Alt')
                    if 'Shift' in accelerator:
                        key_parts.append('Shift')
                    
                    # Get the last part which should be the key
                    key = accelerator.split('-')[-1].lower()
                    
                    # Handle function keys (F1-F12)
                    if key.startswith('f') and key[1:].isdigit():
                        key = key.upper()
                    
                    # Build the key sequence
                    if key_parts:
                        key_sequence = f'<{"-".join(key_parts)}-{key}>'
                    else:
                        key_sequence = f'<{key}>'
                    
                    # Bind the shortcut
                    self.root.bind(key_sequence, lambda e, cmd=command: cmd())
                    self.logger.debug(f"Bound shortcut: {key_sequence} to {command.__name__}")
                    
                except Exception as e:
                    self.logger.warning(f"Could not bind shortcut {accelerator}: {str(e)}")
                    
        except Exception as e:
            self.logger.error(f"Error adding menu item '{label}': {str(e)}")
            # Add the menu item without accelerator if there was an error
            menu.add_command(label=label, command=command, font=SUBMENU_FONT)

    def _change_password_action(self, current_pass, new_pass, confirm_pass, dialog):
        """Handle password change action"""
        try:
            # Validate inputs
            if not current_pass or not new_pass or not confirm_pass:
                messagebox.showerror("خطا", "لطفاً تمام فیلدها را پر کنید.")
                return
                
            if new_pass != confirm_pass:
                messagebox.showerror("خطا", "رمز عبور جدید با تکرار آن مطابقت ندارد.")
                return
                
            if len(new_pass) < 6:
                messagebox.showerror("خطا", "رمز عبور باید حداقل ۶ کاراکتر داشته باشد.")
                return
                
            # Here you would typically call the authentication system to change the password
            # For example:
            # success = self.auth_system.change_password(
            #     self.current_user['username'],
            #     current_pass,
            #     new_pass
            # )
            
            # For now, we'll just show a success message
            success = True
            
            if success:
                messagebox.showinfo("موفقیت", "رمز عبور با موفقیت تغییر یافت.")
                dialog.destroy()
                self.logger.info("Password changed successfully")
            else:
                messagebox.showerror("خطا", "تغییر رمز عبور ناموفق بود. لطفاً رمز عبور فعلی را بررسی کنید.")
                
        except Exception as e:
            self.logger.error(f"Error changing password: {str(e)}")
            messagebox.showerror("خطا", f"خطا در تغییر رمز عبور: {str(e)}")
    
    def _bind_shortcuts(self):
        """Bind keyboard shortcuts to menu commands"""
        for shortcut, command in self.menu_callbacks.items():
            try:
                # Convert accelerator to Tkinter key format
                key_sequence = f'<{shortcut.upper().replace("CTRL+", "Control-").replace("ALT+", "Alt-").replace("SHIFT+", "Shift-")}>'
                self.root.bind(key_sequence, lambda e: command())
            except Exception as e:
                logging.warning(f"Could not bind shortcut {shortcut}: {str(e)}")
    
    def change_password(self, event=None):
        """Show change password dialog"""
        self.logger.info("Opening change password dialog")
        
        try:
            # Create dialog window
            self.dialog = tk.Toplevel(self.root)
            self.dialog.title("تغییر رمز عبور")
            self.dialog.geometry("400x250")
            self.dialog.resizable(False, False)
            self.dialog.transient(self.root)
            self.dialog.grab_set()
            
            # Apply RTL settings to dialog
            self.dialog.option_add('*justify', 'right')
            self.dialog.option_add('*Text.direction', 'rtl')
            
            # Main frame
            main_frame = ttk.Frame(self.dialog, padding="20 15 20 15")
            main_frame.pack(fill=tk.BOTH, expand=True)
            
            # Current password
            ttk.Label(main_frame, text="رمز عبور فعلی:").pack(anchor='e', pady=(0, 5))
            current_pass = ttk.Entry(main_frame, show="*", width=30)
            current_pass.pack(fill=tk.X, pady=(0, 10))
            
            # New password
            ttk.Label(main_frame, text="رمز عبور جدید:").pack(anchor='e', pady=(0, 5))
            new_pass = ttk.Entry(main_frame, show="*", width=30)
            new_pass.pack(fill=tk.X, pady=(0, 10))
            
            # Confirm new password
            ttk.Label(main_frame, text="تکرار رمز عبور جدید:").pack(anchor='e', pady=(0, 5))
            confirm_pass = ttk.Entry(main_frame, show="*", width=30)
            confirm_pass.pack(fill=tk.X, pady=(0, 20))
            
            # Buttons frame
            btn_frame = ttk.Frame(main_frame)
            btn_frame.pack(fill=tk.X, pady=(10, 0))
            
            # Change button
            ttk.Button(
                btn_frame, 
                text="تغییر رمز", 
                command=lambda: self._change_password_action(
                    current_pass.get(),
                    new_pass.get(),
                    confirm_pass.get(),
                    self.dialog
                ),
                style='Accent.TButton'
            ).pack(side=tk.LEFT, padx=5)
            
            # Cancel button
            ttk.Button(
                btn_frame, 
                text="انصراف", 
                command=self.dialog.destroy
            ).pack(side=tk.RIGHT, padx=5)
            
            # Set focus to current password field
            current_pass.focus_set()
            
            # Bind Enter key to change password
            self.dialog.bind('<Return>', lambda e: self._change_password_action(
                current_pass.get(),
                new_pass.get(),
                confirm_pass.get(),
                self.dialog
            ))
            
        except Exception as e:
            self.logger.error(f"Error in change_password: {str(e)}")
            messagebox.showerror("خطا", f"خطا در نمایش پنجره تغییر رمز عبور: {str(e)}")

    def _menu_command(self, command_name):
        """Handle menu commands that don't have explicit handlers"""
        logging.info(f"Menu command: {command_name}")
        messagebox.showinfo("اطلاعات", f"دستور {command_name} در حال حاضر در دسترس نیست.")
    
    # Menu command implementations
    def search_room(self, event=None):
        """Show room search dialog"""
        self.logger.info("Opening room search")
        if hasattr(self.root, 'show_room_search'):
            self.root.show_room_search()
        else:
            self.logger.warning("show_room_search method not found in root")
            messagebox.showinfo("جستجوی اتاق", "صفحه جستجوی اتاق در حال بارگذاری است...")
    
    def search_equipment(self, event=None):
        """Show equipment search dialog"""
        self.logger.info("Opening equipment search")
        if hasattr(self.root, 'show_equipment_search'):
            self.root.show_equipment_search()
        else:
            self.logger.warning("show_equipment_search method not found in root")
            messagebox.showinfo("جستجوی تجهیزات", "صفحه جستجوی تجهیزات در حال بارگذاری است...")
    
    def search_port(self, event=None):
        """Show port search dialog"""
        self.logger.info("Opening port search")
        if hasattr(self.root, 'show_port_search'):
            self.root.show_port_search()
        else:
            self.logger.warning("show_port_search method not found in root")
            messagebox.showinfo("جستجوی پورت", "صفحه جستجوی پورت در حال بارگذاری است...")
    
    def manage_users(self, event=None):
        """Show user management dialog"""
        self.logger.info("Opening user management")
        if not self.current_user.get('is_admin'):
            messagebox.showerror("خطای دسترسی", "شما مجوز دسترسی به مدیریت کاربران را ندارید.")
            return
            
        if hasattr(self.root, 'show_user_management'):
            self.root.show_user_management()
        else:
            self.logger.warning("show_user_management method not found in root")
            messagebox.showinfo("مدیریت کاربران", "صفحه مدیریت کاربران در حال بارگذاری است...")
    
    def manage_equipment(self, event=None):
        """Show equipment management dialog"""
        self.logger.info("Opening equipment management")
        if not self.current_user.get('is_admin'):
            messagebox.showerror("خطای دسترسی", "شما مجوز دسترسی به مدیریت تجهیزات را ندارید.")
            return
            
        if hasattr(self.root, 'show_equipment_management'):
            self.root.show_equipment_management()
        else:
            self.logger.warning("show_equipment_management method not found in root")
            messagebox.showinfo("مدیریت تجهیزات", "صفحه مدیریت تجهیزات در حال بارگذاری است...")
    
    def manage_network(self, event=None):
        """Show network management dialog"""
        self.logger.info("Opening network management")
        if not self.current_user.get('is_admin'):
            messagebox.showerror("خطای دسترسی", "شما مجوز دسترسی به مدیریت شبکه را ندارید.")
            return
            
        if hasattr(self.root, 'show_network_management'):
            self.root.show_network_management()
        else:
            self.logger.warning("show_network_management method not found in root")
            messagebox.showinfo("مدیریت شبکه", "صفحه مدیریت شبکه در حال بارگذاری است...")
    
    def equipment_report(self, event=None):
        """Generate equipment report"""
        self.logger.info("Generating equipment report")
        if hasattr(self.root, 'generate_equipment_report'):
            self.root.generate_equipment_report()
        else:
            self.logger.warning("generate_equipment_report method not found in root")
            messagebox.showinfo("گزارش تجهیزات", "گزارش تجهیزات در حال تولید است...")
    
    def ports_report(self, event=None):
        """Generate ports report"""
        self.logger.info("Generating ports report")
        if hasattr(self.root, 'generate_ports_report'):
            self.root.generate_ports_report()
        else:
            self.logger.warning("generate_ports_report method not found in root")
            messagebox.showinfo("گزارش پورت‌ها", "گزارش پورت‌ها در حال تولید است...")
    
    def users_report(self, event=None):
        """Generate users report"""
        self.logger.info("Generating users report")
        if not self.current_user.get('is_admin'):
            messagebox.showerror("خطای دسترسی", "شما مجوز دسترسی به گزارش کاربران را ندارید.")
            return
            
        if hasattr(self.root, 'generate_users_report'):
            self.root.generate_users_report()
        else:
            self.logger.warning("generate_users_report method not found in root")
            messagebox.showinfo("گزارش کاربران", "گزارش کاربران در حال تولید است...")
    
    def copy(self, event=None):
        """Handle copy command"""
        try:
            self.root.clipboard_clear()
            if hasattr(self.root, 'focused_widget'):
                widget = self.root.focus_get()
                if hasattr(widget, 'get') and hasattr(widget, 'select_present') and widget.select_present():
                    selected = widget.selection_get()
                    self.root.clipboard_append(selected)
                    logging.info("Copied text to clipboard")
        except Exception as e:
            logging.warning(f"Copy failed: {str(e)}")
    
    def paste(self, event=None):
        """Handle paste command"""
        try:
            if hasattr(self.root, 'focused_widget'):
                widget = self.root.focus_get()
                if hasattr(widget, 'insert') and hasattr(widget, 'index'):
                    try:
                        # Get the clipboard content
                        text = self.root.clipboard_get()
                        # Insert at current cursor position
                        widget.insert(tk.INSERT, text)
                        logging.info("Pasted text from clipboard")
                    except tk.TclError:
                        logging.warning("No text in clipboard to paste")
        except Exception as e:
            logging.warning(f"Paste failed: {str(e)}")
    
    def change_password(self, event=None):
        """Show change password dialog"""
        self.logger.info("Opening change password dialog")
        
        # Create dialog window
        dialog = tk.Toplevel(self.root)
        dialog.title("تغییر رمز عبور")
        dialog.geometry("400x250")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Apply RTL settings to dialog
        dialog.option_add('*justify', 'right')
        dialog.option_add('*Text.direction', 'rtl')
        
        # Main frame
        main_frame = ttk.Frame(dialog, padding="20 15 20 15")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(dialog, text="تکرار رمز عبور جدید:").pack(pady=5)
        confirm_pass = tk.Entry(dialog, show="*")
        confirm_pass.pack(pady=5)
        
        def update_password():
            if new_pass.get() != confirm_pass.get():
                messagebox.showerror("خطا", "رمزهای عبور مطابقت ندارند")
                return
                
            result = self.auth_system.change_password(
                self.current_user['username'],
                current_pass.get(),
                new_pass.get()
            )
            
            if result['success']:
                messagebox.showinfo("موفقیت", "رمز عبور با موفقیت تغییر یافت")
                dialog.destroy()
            else:
                messagebox.showerror("خطا", result.get('message', 'خطا در تغییر رمز عبور'))
        
        tk.Button(dialog, text="تغییر رمز عبور", command=update_password).pack(pady=10)

    def system_settings(self):
        messagebox.showinfo("تنظیمات سیستم", "تنظیمات سیستم")
        # TODO: Implement system settings

    def show_help(self):
        help_text = """
        راهنمای استفاده از سیستم IT Search
        
        - برای جستجو از منوی جستجو استفاده کنید
        - برای مدیریت سیستم از منوی مدیریت استفاده کنید
        - برای دریافت گزارش‌ها از منوی گزارش‌ها استفاده کنید
        
        برای اطلاعات بیشتر با پشتیبانی تماس بگیرید.
        """
        messagebox.showinfo("راهنما", help_text)

    def about(self):
        about_text = """
        سیستم IT Search
        
        نسخه: 1.0.0
        

برای اطلاعات بیشتر به مستندات مراجعه نمایید.
"""
        messagebox.showinfo("راهنمای سیستم", help_text)
    
    def about(self, event=None):
        """Show about dialog"""
        logging.info("Showing about dialog")
        about_text = """سیستم مدیریت مرکز داده

نسخه: 3.0.0
تاریخ انتشار: 1403/05/15

© 2024 شرکت فناوری اطلاعات
همه حقوق محفوظ است.
"""
        messagebox.showinfo("درباره نرم‌افزار", about_text)

    def on_exit(self, event=None):
        """Handle exit menu command"""
        if messagebox.askokcancel(
            "تأیید خروج",
            "آیا از خروج از برنامه اطمینان دارید؟",
            parent=self.root
        ):
            logging.info("Application closed by user request")
            try:
                # Save any unsaved data
                if hasattr(self.root, 'on_closing'):
                    self.root.on_closing()
                else:
                    self.root.quit()
            except Exception as e:
                logging.error(f"Error during exit: {str(e)}")
                self.root.quit()
    
# Example usage
if __name__ == "__main__":
    # Initialize root window
    root = tk.Tk()
    root.title("سیستم IT Search")
    root.geometry("800x600")
    
    # Initialize auth system (for demo purposes)
    auth_system = AuthAdapter("db/auth_system.db")
    
    # Example current user (in real app, this comes from login)
    current_user = {
        'username': 'admin',
        'is_admin': True
    }
    
    # Create menu
    menu = ITSearchMenu(root, auth_system, current_user)
    
    # Add main content (placeholder)
    label = tk.Label(root, text="به سیستم IT Search خوش آمدید", font=("Arial", 24))
    label.pack(expand=True)
    
    root.mainloop()
