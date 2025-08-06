import tkinter as tk
from tkinter import ttk, messagebox
import logging
import os
import sys
from datetime import datetime

# Import the authentication system and menu
from auth_adapter import AuthAdapter, UserRole
from itsearch_menu import ITSearchMenu
import logging
from datetime import datetime
import os

# Initialize authentication system
auth_system = AuthAdapter("db/auth_system.db")

# Security settings
SECURITY_ENABLED = True

# Global exception handler
def global_exception_handler(exc_type, exc_value, exc_traceback):
    """Global exception handler for uncaught exceptions"""
    import traceback
    error_msg = f"Uncaught exception: {exc_value}"
    logging.error(error_msg, exc_info=(exc_type, exc_value, exc_traceback))
    
    # Log to file
    try:
        with open("logs/error.log", "a", encoding="utf-8") as f:
            f.write(f"\n{datetime.now()}\n")
            traceback.print_exc(file=f)
    except Exception as e:
        print(f"Failed to write to error log: {e}")

sys.excepthook = global_exception_handler

class DataCenterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("IT Search System v3.0")
        self.root.geometry("1366x768")
        self.root.state('zoomed')
        
        # Initialize authentication
        self.auth_system = auth_system
        self.current_user = None
        
        # Initialize UI
        self._setup_ui()
        
        # Show login screen
        self.show_login_frame()
        
        # Set up closing handler
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        logging.info("ITSearch v3.0 application initialized")
    
    def _setup_ui(self):
        """Setup basic UI elements"""
        # Configure styles
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Configure colors
        self.style.configure('TFrame', background='#f0f0f0')
        self.style.configure('TLabel', background='#f0f0f0', font=('Segoe UI', 10))
        self.style.configure('TButton', font=('Segoe UI', 10))
        self.style.configure('TEntry', font=('Segoe UI', 10))
        
        # Main container
        self.main_container = ttk.Frame(self.root)
        self.main_container.pack(fill=tk.BOTH, expand=True)
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_bar = ttk.Label(
            self.main_container, 
            textvariable=self.status_var,
            relief=tk.SUNKEN, 
            anchor=tk.W
        )
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)
        self.update_status("Ready")
    
    def update_status(self, message):
        """Update status bar message"""
        self.status_var.set(f" {message}")
    
    def show_login_frame(self):
        """Show login frame"""
        # Clear main container
        for widget in self.main_container.winfo_children():
            if widget != self.status_bar:
                widget.destroy()
        
        # Create login frame
        login_frame = ttk.Frame(self.main_container, padding="20")
        login_frame.pack(expand=True)
        
        # Title
        ttk.Label(
            login_frame, 
            text="IT Search System - Login", 
            font=('Segoe UI', 16, 'bold')
        ).grid(row=0, column=0, columnspan=2, pady=20)
        
        # Username
        ttk.Label(login_frame, text="Username:").grid(row=1, column=0, pady=5, sticky='e')
        self.username_var = tk.StringVar()
        username_entry = ttk.Entry(login_frame, textvariable=self.username_var, width=30)
        username_entry.grid(row=1, column=1, pady=5, padx=5)
        
        # Password
        ttk.Label(login_frame, text="Password:").grid(row=2, column=0, pady=5, sticky='e')
        self.password_var = tk.StringVar()
        password_entry = ttk.Entry(login_frame, textvariable=self.password_var, show="*", width=30)
        password_entry.grid(row=2, column=1, pady=5, padx=5)
        
        # Login button
        login_btn = ttk.Button(
            login_frame, 
            text="Login", 
            command=self.handle_login,
            style='Accent.TButton'
        )
        login_btn.grid(row=3, column=0, columnspan=2, pady=20)
        
        # Bind Enter key to login
        password_entry.bind('<Return>', lambda e: self.handle_login())
        
        # Focus username field
        username_entry.focus()
    
    def handle_login(self):
        """Handle login button click"""
        username = self.username_var.get().strip()
        password = self.password_var.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return
        
        # Authenticate user
        result = self.auth_system.login(username, password)
        
        if result['success']:
            self.current_user = {
                'username': result['username'],
                'role': result['role'],
                'is_admin': result['is_admin']
            }
            
            # Log successful login
            logging.info(f"User {username} logged in successfully")
            
            # Show main application
            self.show_main_application()
        else:
            messagebox.showerror("Login Failed", result.get('message', 'Invalid username or password'))
    
    def show_main_application(self):
        """Show main application after successful login"""
        # Clear main container
        for widget in self.main_container.winfo_children():
            if widget != self.status_bar:
                widget.destroy()
        
        # Create main application layout
        main_frame = ttk.Frame(self.main_container)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Update the root window title with username and role
        role = 'مدیر' if self.current_user['is_admin'] else 'کاربر'
        self.root.title(f"سیستم جستجوی IT - {self.current_user['username']} ({role})")
        
        # Configure window properties
        self.root.option_add('*tearOff', False)  # Prevent tear-off menus
        
        # Apply RTL settings
        self.root.tk_setPalette(background='#ffffff')
        self.root.option_add('*justify', 'right')
        self.root.option_add('*Text.direction', 'rtl')
        
        # Initialize the menu system
        self.menu_system = ITSearchMenu(self.root, self.auth_system, self.current_user)
        
        # Configure the root window to use our menu
        self.root.config(menu=self.menu_system.menubar)
        
        # Force update the window to apply changes
        self.root.update_idletasks()
        
        # Configure grid weights
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Content area with padding
        self.content_frame = ttk.Frame(main_frame, padding="15 15 15 15")
        self.content_frame.grid(row=0, column=0, sticky='nsew')
        
        # Configure content frame grid
        self.content_frame.columnconfigure(0, weight=1)
        self.content_frame.rowconfigure(1, weight=1)
        
        # Show welcome message
        self.show_welcome()
        
        # Update status bar
        self.update_status("سیستم آماده به کار است")
        
        # Log successful login
        logging.info(f"User {self.current_user['username']} logged in successfully")
        
        # Set focus to content frame
        self.content_frame.focus_set()
    
    def show_welcome(self):
        """Show welcome message in content area"""
        # Clear existing widgets
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        # Create main container with padding
        container = ttk.Frame(self.content_frame)
        container.pack(expand=True, fill='both', padx=20, pady=20)
        
        # Configure grid weights
        container.columnconfigure(0, weight=1)
        
        # Header frame
        header_frame = ttk.Frame(container)
        header_frame.grid(row=0, column=0, sticky='ew', pady=(0, 20))
        header_frame.columnconfigure(1, weight=1)
        
        # Application title
        ttk.Label(
            header_frame,
            text="سیستم جامع مدیریت مرکز داده",
            font=('Tahoma', 20, 'bold'),
            foreground='#2c3e50'
        ).grid(row=0, column=0, columnspan=2, pady=(0, 10), sticky='w')
        
        # User info frame
        user_frame = ttk.Frame(container)
        user_frame.grid(row=1, column=0, sticky='nsew', pady=10)
        
        # Welcome card
        card = ttk.LabelFrame(
            user_frame,
            text=f"  {self.current_user['username']} عزیز، خوش آمدید  ",
            padding=15
        )
        card.pack(fill='x', pady=10)
        
        # User info
        role = 'مدیر سیستم' if self.current_user['is_admin'] else 'کاربر عادی'
        ttk.Label(
            card,
            text=f"نقش: {role}",
            font=('Tahoma', 11)
        ).pack(anchor='e', pady=5)
        
        # Current date and time
        current_time = datetime.now().strftime("%Y/%m/%d - %H:%M:%S")
        ttk.Label(
            card,
            text=f"زمان ورود: {current_time}",
            font=('Tahoma', 10)
        ).pack(anchor='e', pady=2)
        
        # Quick actions frame
        actions_frame = ttk.LabelFrame(container, text="دسترسی سریع", padding=10)
        actions_frame.grid(row=2, column=0, sticky='ew', pady=20)
        
        # Quick action buttons
        btn_style = {'width': 20, 'padding': 8}
        
        ttk.Button(
            actions_frame,
            text="🔍 جستجوی اتاق",
            command=self.show_room_search,
            style='Accent.TButton',
            **btn_style
        ).pack(side='right', padx=5, pady=5)
        
        if self.current_user['is_admin']:
            ttk.Button(
                actions_frame,
                text="👥 مدیریت کاربران",
                command=self.show_user_management,
                **btn_style
            ).pack(side='right', padx=5, pady=5)
            
            ttk.Button(
                actions_frame,
                text="⚙️ تنظیمات سیستم",
                command=self.show_system_settings,
                **btn_style
            ).pack(side='right', padx=5, pady=5)
        
        ttk.Button(
            actions_frame,
            text="🔒 تغییر رمز عبور",
            command=self.show_change_password,
            **btn_style
        ).pack(side='right', padx=5, pady=5)
        
        # System status frame
        status_frame = ttk.Frame(container)
        status_frame.grid(row=3, column=0, sticky='ew', pady=(20, 0))
        
        # System status indicators
        ttk.Label(
            status_frame,
            text="وضعیت سیستم: ",
            font=('Tahoma', 9)
        ).pack(side='right', padx=5)
        
        status_indicator = ttk.Label(
            status_frame,
            text="فعال",
            foreground='#27ae60',
            font=('Tahoma', 9, 'bold')
        )
        status_indicator.pack(side='right')
        
        # Add some visual separation
        ttk.Separator(container, orient='horizontal').grid(
            row=4, column=0, sticky='ew', pady=20
        )
        
        # Footer
        footer_text = "© 2025 سیستم جامع مدیریت مرکز داده - نسخه 3.0.0"
        ttk.Label(
            container,
            text=footer_text,
            font=('Tahoma', 8),
            foreground='#7f8c8d'
        ).grid(row=5, column=0, pady=(10, 0))
    
    def show_room_search(self):
        """Show room search interface"""
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        
        ttk.Label(
            self.content_frame,
            text="Room Search",
            font=('Segoe UI', 14, 'bold')
        ).pack(pady=10)
        
        # Add search form here
        search_frame = ttk.Frame(self.content_frame)
        search_frame.pack(pady=10, fill=tk.X)
        
        ttk.Label(search_frame, text="Room Number:").grid(row=0, column=0, padx=5, pady=5, sticky='e')
        self.room_var = tk.StringVar()
        ttk.Entry(search_frame, textvariable=self.room_var, width=30).grid(row=0, column=1, padx=5, pady=5, sticky='w')
        
        search_btn = ttk.Button(search_frame, text="Search", command=self.search_rooms)
        search_btn.grid(row=0, column=2, padx=5, pady=5)
        
        # Add results table here
        columns = ("Room", "Switch", "Port", "Description")
        self.tree = ttk.Treeview(self.content_frame, columns=columns, show='headings')
        
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100)
        
        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Add some sample data
        sample_data = [
            ("101", "SW-01", "Gi1/0/1", "Workstation 1"),
            ("101", "SW-01", "Gi1/0/2", "Workstation 2"),
            ("102", "SW-01", "Gi1/0/3", "Printer"),
        ]
        
        for item in sample_data:
            self.tree.insert('', tk.END, values=item)
    
    def search_rooms(self):
        """Handle room search"""
        room = self.room_var.get().strip()
        if not room:
            messagebox.showwarning("Search", "Please enter a room number")
            return
        
        # TODO: Implement actual search logic
        messagebox.showinfo("Search", f"Searching for room: {room}")
    
    def show_add_room(self):
        """Show add new room interface"""
        # TODO: Implement add room interface
        messagebox.showinfo("Add Room", "Add new room functionality will be implemented here")
    
    def show_user_management(self):
        """Show user management interface (admin only)"""
        if not self.current_user['is_admin']:
            messagebox.showerror("Access Denied", "You don't have permission to access this section")
            return
        
        # TODO: Implement user management interface
        messagebox.showinfo("User Management", "User management functionality will be implemented here")
    
    def show_system_settings(self):
        """Show system settings (admin only)"""
        if not self.current_user['is_admin']:
            messagebox.showerror("Access Denied", "You don't have permission to access this section")
            return
        
        # TODO: Implement system settings interface
        messagebox.showinfo("System Settings", "System settings functionality will be implemented here")
    
    def show_change_password(self):
        """Show change password dialog"""
        dialog = tk.Toplevel(self.root)
        dialog.title("تغییر رمز عبور")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Make dialog modal
        dialog.focus_force()
        
        # Configure grid
        dialog.grid_columnconfigure(1, weight=1)
        
        # Current password
        ttk.Label(dialog, text="رمز عبور فعلی:", justify='right').grid(row=0, column=0, padx=5, pady=5, sticky='e')
        current_pass = ttk.Entry(dialog, show="*", width=30, font=('Tahoma', 10))
        current_pass.grid(row=0, column=1, padx=5, pady=5, sticky='ew')
        
        # New password
        ttk.Label(dialog, text="رمز عبور جدید:", justify='right').grid(row=1, column=0, padx=5, pady=5, sticky='e')
        new_pass = ttk.Entry(dialog, show="*", width=30, font=('Tahoma', 10))
        new_pass.grid(row=1, column=1, padx=5, pady=5, sticky='ew')
        
        # Confirm new password
        ttk.Label(dialog, text="تکرار رمز عبور جدید:", justify='right').grid(row=2, column=0, padx=5, pady=5, sticky='e')
        confirm_pass = ttk.Entry(dialog, show="*", width=30, font=('Tahoma', 10))
        confirm_pass.grid(row=2, column=1, padx=5, pady=5, sticky='ew')
        
        # Buttons frame
        btn_frame = ttk.Frame(dialog)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=10)
        
        def change_password():
            current = current_pass.get()
            new = new_pass.get()
            confirm = confirm_pass.get()
            
            if not current or not new or not confirm:
                messagebox.showerror("خطا", "لطفاً تمامی فیلدها را پر کنید")
                return
                
            if len(new) < 6:
                messagebox.showerror("خطا", "رمز عبور باید حداقل 6 کاراکتر باشد")
                return
                
            if new != confirm:
                messagebox.showerror("خطا", "رمزهای عبور وارد شده یکسان نیستند")
                return
                
            # Call auth system to change password
            try:
                result = self.auth_system.change_password(
                    self.current_user['username'],
                    current,
                    new
                )
                
                if result['success']:
                    messagebox.showinfo("موفقیت", "رمز عبور با موفقیت تغییر یافت")
                    dialog.destroy()
                else:
                    messagebox.showerror("خطا", result.get('message', 'خطا در تغییر رمز عبور'))
            except Exception as e:
                messagebox.showerror("خطای سیستم", f"خطایی رخ داد: {str(e)}")
        
        # Buttons
        ttk.Button(btn_frame, text="تغییر رمز عبور", command=change_password).pack(side='right', padx=5)
        ttk.Button(btn_frame, text="انصراف", command=dialog.destroy).pack(side='left', padx=5)
        
        # Center the dialog
        dialog.update_idletasks()
        width = 400
        height = 250
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')
        
        # Focus current password field
        current_pass.focus()
    
    def logout(self):
        """Log out current user"""
        if self.current_user:
            logging.info(f"User {self.current_user['username']} logged out")
            self.current_user = None
        self.show_login_frame()
    
    def on_closing(self):
        """Handle application closing"""
        if messagebox.askokcancel("Quit", "Do you want to quit?"):
            logging.info("Application closed")
            self.root.destroy()
    
    def setup_logging(self):
        """Configure logging with enhanced settings"""
        # Create logs directory if it doesn't exist
        log_dir = 'logs'
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # Create a custom formatter
        class CustomFormatter(logging.Formatter):
            def format(self, record):
                # Add custom formatting here
                record.levelname = f'[{record.levelname}]'
                return super().format(record)
        
        # Configure root logger
        logger = logging.getLogger()
        logger.setLevel(logging.INFO)
        
        # Create file handler
        file_handler = logging.FileHandler(
            os.path.join(log_dir, 'app.log'),
            encoding='utf-8',
            mode='a'
        )
        file_handler.setLevel(logging.INFO)
        
        # Create console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Create formatters and add it to the handlers
        log_format = '%(asctime)s - %(levelname)-8s - %(message)s'
        date_format = '%Y-%m-%d %H:%M:%S'
        formatter = logging.Formatter(log_format, date_format)
        
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # Add handlers to the logger
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
        # Log startup
        logging.info('=' * 80)
        logging.info('Application started')
        logging.info('Logging system initialized')

def main():
    # Create and run application
    root = tk.Tk()
    app = DataCenterApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
