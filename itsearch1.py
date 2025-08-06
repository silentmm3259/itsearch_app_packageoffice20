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

# Import new unified authentication system
try:
    from core_auth_system import auth_system
    from backup_system_core import backup_system
    SECURITY_ENABLED = True
    print("✅ New unified authentication system loaded successfully")
except ImportError as e:
    error_msg = f"Authentication system import failed: {e}"
    print(f"Warning: {error_msg}")
    SECURITY_ENABLED = False
except Exception as e:
    error_msg = f"Authentication system initialization failed: {e}"
    print(f"Warning: {error_msg}")
    SECURITY_ENABLED = False

# Setup logging directory
try:
    log_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "LOG")
    os.makedirs(log_dir, exist_ok=True)
    
    # Initialize loggers
    itsearch_logger = logging.getLogger('itsearch')
    error_logger = logging.getLogger('errors')
    user_logger = logging.getLogger('user_actions')
    db_logger = logging.getLogger('database')
    
    # Set log levels
    itsearch_logger.setLevel(logging.INFO)
    error_logger.setLevel(logging.ERROR)
    user_logger.setLevel(logging.INFO)
    db_logger.setLevel(logging.INFO)
    
    # Create formatter
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    # Add file handlers with UTF-8 encoding
    try:
        file_handler = logging.FileHandler(os.path.join(log_dir, 'itsearch.log'), encoding='utf-8')
        error_handler = logging.FileHandler(os.path.join(log_dir, 'error.log'), encoding='utf-8')
    except Exception:
        file_handler = logging.FileHandler(os.path.join(log_dir, 'itsearch.log'))
        error_handler = logging.FileHandler(os.path.join(log_dir, 'error.log'))
    
    file_handler.setFormatter(formatter)
    error_handler.setFormatter(formatter)
    error_handler.setLevel(logging.ERROR)
    
    # Add console handler with UTF-8 support
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    
    # Set console encoding to UTF-8 if possible
    try:
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    
    # Add handlers to loggers
    for logger in [itsearch_logger, error_logger, user_logger, db_logger]:
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
        logger.addHandler(file_handler)
        logger.addHandler(error_handler)
        logger.addHandler(console_handler)
    
    itsearch_logger.info("Logging system initialized")
    
except Exception as e:
    print(f"Error initializing logging: {e}")
    logging.basicConfig(level=logging.INFO)
    logging.error(f"Failed to initialize logging system: {e}")

# Legacy setup for backward compatibility
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def log_fallback_error(msg):
    try:
        with open(
            os.path.join(log_dir, "error_fallback.log"), "a", encoding="utf-8"
        ) as f:
            f.write(msg + "\n")
    except Exception:
        pass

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

sys.excepthook = global_exception_handler

class DataCenterApp:
    DB_NAME = "db/encrypted_data_center.db"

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
        
        # Initialize basic attributes
        self.language = "en"
        self.conn = None
        self.current_user = None
        self.room_entry_form = None
        self.entries = {}
        self.style = ttk.Style()
        self.root.tk.call("tk", "scaling", 1.0)
        
        # Initialize field settings for direct manipulation
        self.field_settings = {}
        self.original_sizes = {}
        self.selected_widget = None
        self.selected_widget_type = None
        self.drag_start = None
        self.resize_mode = None
        
        # UI adjustment panel reference
        self.ui_adjustment_panel = None
        
        # Initialize fonts with fallback
        self._initialize_fonts()
        
        # Configure styles
        self.configure_styles()
        
        # Create database
        self.create_database()
        
        # Show login frame
        self.show_login_frame()
        
        # Set up closing handler
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        logging.info("Application initialized")
        itsearch_logger.info("ITSearch application initialized with enhanced features")

    def _initialize_systems(self):
        """Initialize security, database, and other systems"""
        try:
            # Initialize database optimizer
            if SECURITY_ENABLED:
                try:
                    from database_optimizer import DatabaseOptimizer
                    self.db_optimizer = DatabaseOptimizer(self.DB_NAME)
                    self.db_optimizer.optimize_tables()
                    logging.info("Database optimizer initialized")
                except ImportError:
                    logging.warning("Database optimizer not available")
            
        except Exception as e:
            log_error(error_logger, "initialize_systems_error", f"Failed to initialize systems: {e}", {"function": "_initialize_systems", "traceback": traceback.format_exc()})
            logging.error(f"Failed to initialize systems: {e}")

    def _initialize_fonts(self):
        """Initialize fonts with fallback support"""
        try:
            # Get fonts from font manager
            if SECURITY_ENABLED:
                try:
                    from font_manager import font_manager
                    self.custom_font = font_manager.get_persian_font(12)
                    self.title_font = font_manager.get_persian_font(10, "bold")
                    font_manager.configure_style_fonts(self.style)
                except ImportError:
                    self.custom_font = Font(family="Vazir", size=12)
                    self.title_font = Font(family="Vazir", size=10, weight="bold")
            else:
                self.custom_font = Font(family="Arial", size=12)
                self.title_font = Font(family="Arial", size=10, weight="bold")
                
        except Exception as e:
            self.custom_font = Font(family="Arial", size=12)
            self.title_font = Font(family="Arial", size=10, weight="bold")
            log_error(error_logger, "font_init_error", f"Font initialization failed, using fallback: {e}", {"function": "_initialize_fonts", "traceback": traceback.format_exc()})
            logging.warning(f"Font initialization failed, using fallback: {e}")

    def setup_logging(self):
        """Setup logging configuration"""
        try:
            pass
        except Exception as e:
            log_error(error_logger, "setup_logging_error", f"Failed to setup logging: {e}", {"function": "setup_logging", "traceback": traceback.format_exc()})
            logging.error(f"Failed to setup logging: {e}")

    def on_closing(self):
        try:
            if self.conn:
                self.conn.close()
            if SECURITY_ENABLED and hasattr(self, 'db_optimizer'):
                self.db_optimizer.close_connection()
        except Exception:
            pass
        self.root.destroy()

    def disable_main_window(self):
        """Disable the main window when a modal dialog is open"""
        try:
            self.root.attributes('-disabled', True)
            logging.info("Main window disabled")
        except Exception as e:
            log_error(error_logger, "disable_main_window_error", f"Failed to disable main window: {e}", {"function": "disable_main_window", "traceback": traceback.format_exc()})
            logging.error(f"Failed to disable main window: {e}")

    def enable_main_window(self):
        """Enable the main window when modal dialog is closed"""
        try:
            self.root.attributes('-disabled', False)
            logging.info("Main window enabled")
        except Exception as e:
            log_error(error_logger, "enable_main_window_error", f"Failed to enable main window: {e}", {"function": "enable_main_window", "traceback": traceback.format_exc()})
            logging.error(f"Failed to enable main window: {e}")

    def configure_styles(self):
        self.style.configure("Success.TButton", font=("Arial", 12, "bold"), foreground="white", background="#27AE60", padding=8, relief="flat", borderwidth=0)
        self.style.map("Success.TButton", background=[("active", "#229954"), ("pressed", "#1E8449")], relief=[("active", "flat"), ("pressed", "flat")], foreground=[("active", "white"), ("pressed", "white")])
        
        self.style.configure("Danger.TButton", font=("Arial", 12, "bold"), foreground="white", background="#E74C3C", padding=8, relief="flat", borderwidth=0)
        self.style.map("Danger.TButton", background=[("active", "#C0392B"), ("pressed", "#A93226")], relief=[("active", "flat"), ("pressed", "flat")], foreground=[("active", "white"), ("pressed", "white")])
        
        self.style.configure("Primary.TButton", font=("Arial", 12, "bold"), foreground="white", background="#3498DB", padding=8, relief="flat", borderwidth=0)
        self.style.map("Primary.TButton", background=[("active", "#2980B9"), ("pressed", "#21618C")], relief=[("active", "flat"), ("pressed", "flat")], foreground=[("active", "white"), ("pressed", "white")])
        
        self.style.configure("Info.TButton", font=("Arial", 12, "bold"), foreground="white", background="#17A2B8", padding=8, relief="flat", borderwidth=0)
        self.style.map("Info.TButton", background=[("active", "#138496"), ("pressed", "#117A8B")], relief=[("active", "flat"), ("pressed", "flat")], foreground=[("active", "white"), ("pressed", "white")])
        
        self.style.configure("Warning.TButton", font=("Arial", 12, "bold"), foreground="white", background="#F39C12", padding=8, relief="flat", borderwidth=0)
        self.style.map("Warning.TButton", background=[("active", "#D68910"), ("pressed", "#B7950B")], relief=[("active", "flat"), ("pressed", "flat")], foreground=[("active", "white"), ("pressed", "white")])
        
        self.style.configure("Custom.TLabel", font=("Arial", 11, "bold"), foreground="#2C3E50", background="white", padding=5)
        
        self.style.configure("Modern.TEntry", fieldbackground="white", borderwidth=1, relief="solid", padding=5)
        
        self.style.configure("Modern.TFrame", background="#F8F9FA", relief="flat", borderwidth=0)
        
        self.style.configure("Modern.TLabelframe", background="#F8F9FA", relief="flat", borderwidth=1, bordercolor="#DEE2E6")
        self.style.configure("Modern.TLabelframe.Label", font=("Arial", 12, "bold"), foreground="#495057", background="#F8F9FA")
        
        self.style.configure("Modern.Treeview", background="white", foreground="#495057", fieldbackground="white", borderwidth=1, relief="solid")
        self.style.configure("Modern.Treeview.Heading", font=("Arial", 10, "bold"), background="#E9ECEF", foreground="#495057", relief="flat")
        self.style.map("Modern.Treeview.Heading", background=[("active", "#DEE2E6")])
        
        logging.info("Configured modern ttk styles")

    def update_title(self):
        self.root.title(get_text(self.language, "app_title"))

    def create_database(self):
        try:
            os.makedirs(os.path.dirname(self.DB_NAME), exist_ok=True)
            self.conn = sqlite3.connect(self.DB_NAME)
            cursor = self.conn.cursor()
            
            if SECURITY_ENABLED and hasattr(self, 'db_optimizer'):
                cursor.execute("PRAGMA journal_mode=WAL")
                cursor.execute("PRAGMA synchronous=NORMAL")
                cursor.execute("PRAGMA cache_size=10000")
                cursor.execute("PRAGMA temp_store=MEMORY")
                logging.info("Database optimized with WAL mode and performance settings")
            
            cursor.execute("DROP TABLE IF EXISTS users")  # Remove old users table
            cursor.execute(
                """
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
            """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS datacenters (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    dc_number TEXT NOT NULL,
                    floor INTEGER NOT NULL,
                    corridor INTEGER NOT NULL,
                    rack_name TEXT,
                    switch_number TEXT
                )
            """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS hq_info (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    hq_number TEXT NOT NULL,
                    scope_number TEXT NOT NULL,
                    ip_base TEXT NOT NULL,
                    cidr INTEGER,
                    network_id TEXT,
                    subnet_mask TEXT,
                    start_ip TEXT,
                    end_ip TEXT,
                    gateway TEXT,
                    total_ips INTEGER,
                    usable_ips INTEGER,
                    broadcast TEXT,
                    allocated_ips INTEGER NOT NULL DEFAULT 0,
                    UNIQUE(hq_number, scope_number)
                )
            """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS ip_reservations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    hq_number TEXT NOT NULL,
                    scope_number TEXT NOT NULL,
                    ip_address TEXT NOT NULL UNIQUE,
                    username TEXT NOT NULL,
                    department TEXT NOT NULL,
                    national_code TEXT NOT NULL UNIQUE
                )
            """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS ip_ranges (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    hq_number TEXT NOT NULL,
                    scope_number TEXT NOT NULL,
                    range_prefix TEXT NOT NULL,
                    UNIQUE(hq_number, scope_number),
                    UNIQUE(range_prefix)
                )
            """
            )
            required_columns = ["start_ip", "end_ip", "gateway", "allocated_ips"]
            cursor.execute("PRAGMA table_info(hq_info)")
            existing_columns = {col[1] for col in cursor.fetchall()}
            for col in required_columns:
                if col not in existing_columns:
                    cursor.execute(f"ALTER TABLE hq_info ADD COLUMN {col} TEXT")
                    if col == "allocated_ips":
                        cursor.execute("UPDATE hq_info SET allocated_ips = 0 WHERE allocated_ips IS NULL")
            
            ip_ranges_required_columns = ["hq_number", "scope_number", "range_prefix"]
            cursor.execute("PRAGMA table_info(ip_ranges)")
            ip_ranges_existing_columns = {col[1] for col in cursor.fetchall()}
            for col in ip_ranges_required_columns:
                if col not in ip_ranges_existing_columns:
                    cursor.execute(f"ALTER TABLE ip_ranges ADD COLUMN {col} TEXT")
            
            rooms_required_columns = ["patch_panel", "data_center_number", "photo_path", "switch_number", "port_number", "corridor", "floor"]
            cursor.execute("PRAGMA table_info(rooms)")
            rooms_existing_columns = {col[1] for col in cursor.fetchall()}
            for col in rooms_required_columns:
                if col not in rooms_existing_columns:
                    cursor.execute(f"ALTER TABLE rooms ADD COLUMN {col} TEXT")
            
            index_queries = [
                "CREATE INDEX IF NOT EXISTS idx_hq_info ON hq_info(hq_number, scope_number)",
                "CREATE INDEX IF NOT EXISTS idx_ip_reservations ON ip_reservations(ip_address)",
                "CREATE INDEX IF NOT EXISTS idx_rooms ON rooms(room_number)",
                "CREATE INDEX IF NOT EXISTS idx_rooms_floor_corridor ON rooms(floor, corridor)",
                "CREATE INDEX IF NOT EXISTS idx_rooms_switch_port ON rooms(switch_number, port_number)",
                "CREATE INDEX IF NOT EXISTS idx_datacenters_floor_corridor ON datacenters(floor, corridor)",
            ]
            for query in index_queries:
                cursor.execute(query)
            
            try:
                cursor.execute("ALTER TABLE datacenters ADD COLUMN rack_name TEXT")
                logging.info("Added rack_name column to datacenters table")
            except sqlite3.OperationalError as e:
                if "duplicate column name" not in str(e).lower():
                    logging.error(f"Error adding rack_name column: {e}")
            
            try:
                cursor.execute("ALTER TABLE datacenters ADD COLUMN switch_number TEXT")
                logging.info("Added switch_number column to datacenters table")
            except sqlite3.OperationalError as e:
                if "duplicate column name" not in str(e).lower():
                    logging.error(f"Error adding switch_number column: {e}")
            
            try:
                cursor.execute("ALTER TABLE rooms ADD COLUMN patch_panel TEXT")
                logging.info("Added patch_panel column to rooms table")
            except sqlite3.OperationalError as e:
                if "duplicate column name" not in str(e).lower():
                    logging.error(f"Error adding patch_panel column: {e}")
            
            self.conn.commit()
            logging.info("Database created successfully with enhanced features")
            log_database_operation("database", "create_database", "Database created or connected", {"db_name": self.DB_NAME})
            itsearch_logger.info(f"Database created or connected: {self.DB_NAME}")
        except sqlite3.Error as e:
            error_msg = get_text(self.language, "db_error").format(str(e))
            self.show_error(error_msg)
            logging.error(f"Database creation failed: {str(e)}")
            if self.conn:
                self.conn.close()
                self.conn = None

    def show_error(self, message):
        show_error_message(get_text(self.language, "error"), message, user=getattr(self, 'current_user', None))
        logging.error(f"Displayed error: {message}")

    def show_info(self, message):
        show_success_message(get_text(self.language, "success"), message, user=getattr(self, 'current_user', None))
        logging.info(f"Displayed info: {message}")

    def show_temp_tooltip(self, widget, text, duration=5000):
        tooltip = tk.Toplevel(widget)
        tooltip.wm_overrideredirect(True)
        x = widget.winfo_rootx() + widget.winfo_width() + 10
        y = widget.winfo_rooty()
        tooltip.geometry(f"+{x}+{y}")
        label = tk.Label(tooltip, text=text, bg="#333", fg="white", font=("Segoe UI", 10), padx=8, pady=4, relief="solid", bd=1)
        label.pack()
        def destroy_tooltip():
            if tooltip.winfo_exists():
                tooltip.destroy()
        tooltip.after(duration, destroy_tooltip)
        widget.tooltip_window = tooltip
        def on_leave(event):
            destroy_tooltip()
        widget.bind('<Leave>', on_leave, add='+')

    def show_login_frame(self):
        try:
            for widget in self.root.winfo_children():
                widget.destroy()
            outer_frame = tk.Frame(self.root, bg="#F8F9FA")
            outer_frame.pack(fill="both", expand=True)
            shadow = tk.Frame(outer_frame, bg="#D6DBDF")
            shadow.place(relx=0.5, rely=0.5, anchor="center", width=230, height=150, x=3, y=3)
            card = tk.Frame(
                outer_frame,
                bg="white",
                bd=2,
                relief="groove",
                highlightthickness=0
            )
            card.place(relx=0.5, rely=0.5, anchor="center", width=280, height=200)
            shadow.place(relx=0.5, rely=0.5, anchor="center", width=290, height=210, x=3, y=3)
            username_label = tk.Label(
                card,
                text="👤 " + get_text(self.language, "username"),
                font=("Segoe UI", 12, "bold"),
                bg="white",
                fg="#00C853"
            )
            username_label.grid(row=0, column=0, sticky="w", padx=(12, 4), pady=(16, 4))
            username_entry = tk.Entry(card, font=("Segoe UI", 12), width=14, bg="#F8F9FA", relief="flat")
            username_entry.grid(row=0, column=1, padx=(4, 12), pady=(16, 4), sticky="w")
            username_entry.insert(0, "admin")
            username_entry.bind('<Enter>', lambda e: self.show_temp_tooltip(username_entry, "نام کاربری را وارد کنید (۳ تا ۲۰ کاراکتر)", 5000))
            password_label = tk.Label(
                card,
                text="🔒 " + get_text(self.language, "password"),
                font=("Segoe UI", 12, "bold"),
                bg="white",
                fg="#00C853"
            )
            password_label.grid(row=1, column=0, sticky="w", padx=(12, 4), pady=4)
            password_entry = tk.Entry(
                card, font=("Segoe UI", 12), width=14, show="*", bg="#F8F9FA", relief="flat"
            )
            password_entry.grid(row=1, column=1, padx=(4, 12), pady=4, sticky="w")
            password_entry.insert(0, "Admin@123")
            password_entry.bind('<Enter>', lambda e: self.show_temp_tooltip(password_entry, "رمز عبور قوی وارد کنید (حداقل ۸ کاراکتر)", 5000))
            style = ttk.Style()
            style.configure(
                "CustomLogin.TButton",
                font=("Segoe UI", 13, "bold"),
                foreground="#00C853",
                background="#263238",
                borderwidth=2,
                relief="flat",
                padding=4,
            )
            style.map(
                "CustomLogin.TButton",
                background=[("active", "#37474F"), ("pressed", "#1B2327")],
                foreground=[("active", "#69F0AE"), ("pressed", "#00C853")],
            )
            login_button = ttk.Button(
                card,
                text="🌟 " + get_text(self.language, "login"),
                style="CustomLogin.TButton",
                command=lambda: self.validate_login(username_entry.get(), password_entry.get()),
            )
            login_button.grid(row=2, column=0, columnspan=2, pady=(12, 6), padx=12, sticky="ew")
            def on_login_enter(event):
                try:
                    if username_entry.winfo_exists() and password_entry.winfo_exists():
                        username = username_entry.get()
                        password = password_entry.get()
                        self.validate_login(username, password)
                except tk.TclError:
                    pass
                except Exception as e:
                    logging.error(f"Error in on_login_enter: {e}")
            username_entry.bind("<Return>", on_login_enter)
            password_entry.bind("<Return>", on_login_enter)
            card.grid_columnconfigure(0, weight=0)
            card.grid_columnconfigure(1, weight=1)
            self.root.update()
            logging.info("Login frame displayed")
        except Exception as e:
            error_msg = get_text(self.language, "form_render_error").format(str(e))
            self.show_error(error_msg)
            logging.error(f"Failed to display login frame: {e}")
            def validate_login(self, username, password):
        try:
            if not SECURITY_ENABLED or not hasattr(self, 'auth_system'):
                show_error_message("خطا در ورود", "سیستم احراز هویت در دسترس نیست.", user=username)
                return
            
            success, message = self.auth_system.authenticate_user(username, password)
            if success:
                self.current_user = username
                self.current_user_role = self.get_user_role(username)
                self.show_main_frame()
                logging.info(f"User {username} ({self.current_user_role}) logged in successfully with unified auth system")
                if 'user_logger' in globals():
                    log_user_action(user_logger, "login_success", {"username": username, "role": self.current_user_role})
                if 'itsearch_logger' in globals():
                    itsearch_logger.info(f"User {username} ({self.current_user_role}) logged in successfully")
            else:
                show_error_message("خطا در ورود", message, user=username)
                logging.warning(f"Authentication failed for {username}: {message}")
                if 'user_logger' in globals():
                    log_user_action(user_logger, "login_failed", {"username": username, "error": message})
        except Exception as e:
            error_msg = get_text(self.language, "db_error").format(str(e))
            self.show_error(error_msg)
            if 'error_logger' in globals():
                log_error(error_logger, "login_error", f"Login error: {str(e)}", {"username": username})
            if 'itsearch_logger' in globals():
                itsearch_logger.error(f"Login failed for user {username}: {str(e)}")

    def get_user_role(self, username: str) -> str:
        """دریافت نقش کاربر فقط از سیستم احراز هویت یکپارچه"""
        try:
            if SECURITY_ENABLED and hasattr(self, 'auth_system'):
                role = self.auth_system.get_user_role(username)
                return role.upper() if role else "GUEST"
            return "GUEST"
        except Exception as e:
            logging.error(f"Failed to get user role: {e}")
            return "GUEST"

    def show_force_password_change_dialog(self):
        try:
            for widget in self.root.winfo_children():
                widget.destroy()
            from force_password_change_dialog import show_force_password_change_dialog
            dialog = show_force_password_change_dialog(
                self.root,
                self.current_user,
                self.auth_system,
                self.language
            )
            self.root.wait_window(dialog.dialog)
            self.show_background_only_then_menu()
        except Exception as e:
            logging.error(f"Failed to show force password change dialog: {e}")
            self.show_background_only_then_menu()

    def toggle_language(self):
        try:
            self.language = "fa" if self.language == "en" else "en"
            self.update_title()
            self.show_main_frame()
            self.show_motion_toast(f"زبان به {self.language} تغییر یافت")
            logging.info(f"Language toggled to: {self.language}")
        except Exception as e:
            error_msg = get_text(self.language, "form_render_error").format(str(e))
            self.show_motion_toast(error_msg)
            logging.error(f"Failed to toggle language: {str(e)}")

    def ensure_menu_on_top(self):
        if hasattr(self, "menu_frame") and self.menu_frame.winfo_exists():
            self.menu_frame.lift()
        if hasattr(self, "menu_button") and self.menu_button.winfo_exists():
            self.menu_button.lift()
        self.root.update()

    def show_background_only_then_menu(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill="both", expand=True)
        image_path = "1.png"
        try:
            if not os.path.exists(image_path):
                raise FileNotFoundError(f"Image file not found at {image_path}")
            img = Image.open(image_path)
            window_width = self.root.winfo_screenwidth()
            window_height = self.root.winfo_screenheight()
            img = img.resize((window_width, window_height), Image.Resampling.BICUBIC)
            self.bg_image = ImageTk.PhotoImage(img)
            bg_label = tk.Label(main_frame, image=self.bg_image)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            bg_label.lower()
            logging.info(f"Background image loaded: {image_path}, size: {window_width}x{window_height}")
        except Exception as e:
            messagebox.showerror("خطا در بارگذاری تصویر پس‌زمینه", f"تصویر پس‌زمینه یافت نشد یا خراب است: {image_path}\n{e}")
            logging.error(f"Failed to load background image: {str(e)}")
        def on_first_click(event=None):
            self.root.unbind("<Button-1>")
            self.show_main_frame()
        self.root.bind("<Button-1>", on_first_click)

    def show_main_frame(self):
        try:
            for widget in self.root.winfo_children():
                widget.destroy()
            self.root.geometry("800x600")
            self.root.resizable(True, True)
            main_frame = ttk.Frame(self.root)
            main_frame.pack(fill="both", expand=True)
            image_path = "1.png"
            try:
                if not os.path.exists(image_path):
                    raise FileNotFoundError(f"Image file not found at {image_path}")
                img = Image.open(image_path)
                window_width = self.root.winfo_screenwidth()
                window_height = self.root.winfo_screenheight()
                img = img.resize((window_width, window_height), Image.Resampling.BICUBIC)
                self.bg_image = ImageTk.PhotoImage(img)
                bg_label = tk.Label(main_frame, image=self.bg_image)
                bg_label.place(x=0, y=0, relwidth=1, relheight=1)
                bg_label.lower()
                logging.info(f"Background image loaded: {image_path}, size: {window_width}x{window_height}")
            except Exception as e:
                messagebox.showerror("خطا در بارگذاری تصویر پس‌زمینه", f"تصویر پس‌زمینه یافت نشد یا خراب است: {image_path}\n{e}")
                logging.error(f"Failed to load background image: {str(e)}")

            self.menu_frame = tk.Frame(main_frame, bg="#2C3E50", bd=0, relief="flat")
            self.menu_frame.place(anchor="ne", relx=0.98, y=15)
            menu_icon = "☰" if self.language == "en" else "☰"
            self.menu_button = tk.Menubutton(
                self.menu_frame,
                text=menu_icon,
                font=("Arial", 16, "bold"),
                fg="white",
                bg="#34495E",
                activebackground="#2C3E50",
                activeforeground="white",
                bd=0,
                relief="flat",
                padx=12,
                pady=8,
                cursor="hand2"
            )
            self.menu_button.pack(padx=2, pady=2)
            self.menu_button.lift()
            menu = tk.Menu(self.menu_button, tearoff=0, font=self.custom_font, 
                          bg="#34495E", fg="white", activebackground="#2C3E50", 
                          activeforeground="white", relief="flat", bd=0)
            self.menu_button["menu"] = menu
            if hasattr(self, 'current_user_role') and self.current_user_role == "ROOT":
                menu_commands = [
                    ("🏢", "enter_dc_info", self.show_dc_entry),
                    ("📝", "enter_room_info", self.show_room_entry),
                    ("🌐", "define_ip_range", self.show_ip_range_entry),
                    ("📥", "import_backup", self.show_import_backup_menu),
                    ("🌍", "change_language", self.toggle_language),
                    ("🚪", "logout", self.logout),
                ]
            elif hasattr(self, 'current_user_role') and self.current_user_role == "ADMIN":
                menu_commands = [
                    ("🏢", "enter_dc_info", self.show_dc_entry),
                    ("📝", "enter_room_info", self.show_room_entry),
                    ("🌐", "define_ip_range", self.show_ip_range_entry),
                    ("🌍", "change_language", self.toggle_language),
                    ("🚪", "logout", self.logout),
                ]
            elif hasattr(self, 'current_user_role') and self.current_user_role == "GUEST":
                menu_commands = [
                    ("🔍", "search_edit_room", self.show_room),
                    ("🌍", "change_language", self.toggle_language),
                    ("🚪", "logout", self.logout),
                ]
            else:
                menu_commands = [
                    ("🌍", "change_language", self.toggle_language),
                    ("🚪", "logout", self.logout),
                ]
            for icon, label_key, command in menu_commands:
                if label_key == "logout":
                    menu.add_separator()
                menu.add_command(
                    label=f"{icon} {get_text(self.language, label_key)}", 
                    command=command
                )
                logging.info(
                    f"Added menu item: {label_key} -> {get_text(self.language, label_key)}"
                )
            if hasattr(self, 'current_user_role') and self.current_user_role == "ROOT":
                menu.add_separator()
                menu.add_command(label=f"❌ {get_text(self.language, 'root_database_manager')}", command=self.show_root_delete_menu)
                menu.add_command(label=f"💾 {get_text(self.language, 'root_backup_manager')}", command=self.show_root_backup_menu)
                menu.add_command(label=f"👥 {get_text(self.language, 'user_management_title')}", command=self.show_root_user_management)
                menu.add_separator()
                menu.add_command(label="🧪 Test Success Toast", command=lambda: self.show_motion_toast("عملیات با موفقیت انجام شد!"))
                menu.add_command(label="🧪 Test Error Toast", command=lambda: self.show_motion_toast("خطا در انجام عملیات!"))
                menu.add_command(label="🧪 Test Warning Toast", command=lambda: self.show_motion_toast("هشدار: این عملیات قابل بازگشت نیست!"))
                menu.add_command(label="🧪 Test Info Toast", command=lambda: self.show_motion_toast("اطلاعات: سیستم به‌روزرسانی شد"))
            self.content_frame = ttk.Frame(main_frame)
            self.content_frame.pack(fill="both", expand=True, padx=10, pady=10)
            self.status_frame = ttk.Frame(main_frame, relief="sunken", borderwidth=1)
            self.status_frame.pack(side="bottom", fill="x", padx=5, pady=2)
            self.db_status_label = ttk.Label(self.status_frame, text="🟢 Database: Connected", font=("Arial", 9))
            self.db_status_label.pack(side="left", padx=5, pady=2)
            self.records_label = ttk.Label(self.status_frame, text="📊 Records: 0", font=("Arial", 9))
            self.records_label.pack(side="left", padx=15, pady=2)
            self.last_update_label = ttk.Label(self.status_frame, text="🕒 Last Update: Never", font=("Arial", 9))
            self.last_update_label.pack(side="left", padx=15, pady=2)
            user_role = getattr(self, 'current_user_role', 'guest')
            self.user_label = ttk.Label(self.status_frame, text=f"👤 User: {self.current_user} ({user_role})", font=("Arial", 9))
            self.user_label.pack(side="right", padx=5, pady=2)
            self.ensure_menu_on_top()
            try:
                self.root.state("zoomed")
            except Exception:
                self.root.attributes("-fullscreen", True)
            logging.info("Main frame displayed")
        except Exception as e:
            error_msg = get_text(self.language, "form_render_error").format(str(e))
            self.show_error(error_msg)
            logging.error(f"Failed to display main frame: {e}")
            def show_room_entry(self):
        try:
            for widget in self.content_frame.winfo_children():
                widget.destroy()
            self.content_frame.pack_forget()
            self.content_frame.pack(fill="both", expand=True, padx=10, pady=10)
            self.room_entry_form = RoomEntryForm(
                self.content_frame,
                self.DB_NAME,
                self.custom_font,
                self.title_font,
                self.language,
                self.conn,
                self,
            )
            if hasattr(self, 'current_user_role') and self.current_user_role == "GUEST":
                self.room_entry_form.disable_non_search_actions()
            
            try:
                cursor = self.conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM rooms")
                room_count = cursor.fetchone()[0]
                self.update_records_count(room_count)
                self.update_status_bar(room_count)
            except Exception as e:
                logging.error(f"Error getting room count: {e}")
            
            self.ensure_menu_on_top()
            logging.info("Room Entry form displayed")
        except Exception as e:
            error_msg = get_text(self.language, "form_render_error").format(str(e))
            self.show_error(error_msg)
            logging.error(f"Failed to display Room Entry form: {e}\n{traceback.format_exc()}")

    def get_room_form_widgets(self):
        try:
            widgets = {
                'entries': {},
                'labels': [],
                'treeview': None,
                'frames': []
            }
            
            if hasattr(self, 'room_entry_form') and self.room_entry_form:
                def collect_widgets(parent):
                    try:
                        for child in parent.winfo_children():
                            if isinstance(child, (ttk.Entry, ttk.Combobox)):
                                widget_name = self.get_widget_name(child)
                                widgets['entries'][widget_name] = child
                                logging.info(f"Found entry: {widget_name}")
                            elif isinstance(child, ttk.Label):
                                widgets['labels'].append(child)
                                logging.info(f"Found label: {child.cget('text') if hasattr(child, 'cget') else 'Unknown'}")
                            elif isinstance(child, ttk.Treeview):
                                widgets['treeview'] = child
                                logging.info("Found treeview")
                            elif isinstance(child, (ttk.Frame, ttk.LabelFrame)):
                                widgets['frames'].append(child)
                            collect_widgets(child)
                    except Exception as e:
                        logging.error(f"Error collecting widgets from {parent}: {e}")
                collect_widgets(self.room_entry_form)
                if not widgets['treeview']:
                    collect_widgets(self.content_frame)
                logging.info(f"Collected widgets: {len(widgets['entries'])} entries, {len(widgets['labels'])} labels, treeview: {widgets['treeview'] is not None}")
            return widgets
        except Exception as e:
            logging.error(f"Failed to get room form widgets: {e}")
            return {'entries': {}, 'labels': [], 'treeview': None, 'frames': []}

    def get_widget_name(self, widget):
        try:
            if hasattr(widget, 'cget'):
                try:
                    text = widget.cget('text')
                    if text and len(text.strip()) > 0:
                        return text.strip()
                except:
                    pass
                try:
                    placeholder = widget.cget('placeholder')
                    if placeholder:
                        return placeholder
                except:
                    pass
            return f"{type(widget).__name__}_{id(widget)}"
        except Exception as e:
            logging.error(f"Failed to get widget name: {e}")
            return f"Unknown_{id(widget)}"
            def enable_direct_field_manipulation(self):
        if getattr(self, 'current_user', None) != 'ROOT':
            return
        try:
            if hasattr(self, 'room_entry_form') and self.room_entry_form:
                widgets = self.get_room_form_widgets()
                logging.info(f"Found {len(widgets['entries'])} entries, {len(widgets['labels'])} labels, treeview: {widgets['treeview'] is not None}")
                for entry_name, entry in widgets['entries'].items():
                    if isinstance(entry, (ttk.Entry, ttk.Combobox)):
                        try:
                            self.original_sizes[entry] = {
                                'width': entry.cget('width') if hasattr(entry, 'cget') else 8,
                                'font': entry.cget('font') if hasattr(entry, 'cget') else ("Segoe UI", 10)
                            }
                        except:
                            self.original_sizes[entry] = {'width': 8, 'font': ("Segoe UI", 10)}
                        entry.bind("<Button-1>", lambda e, w=entry: self.select_widget_for_manipulation(w, "Entry"))
                        entry.bind("<B1-Motion>", self.on_widget_drag)
                        entry.bind("<ButtonRelease-1>", self.on_widget_release)
                        entry.bind("<Enter>", lambda e, w=entry: self.on_widget_hover(w))
                        entry.bind("<Leave>", lambda e, w=entry: self.on_widget_leave(w))
                        logging.info(f"Added bindings to entry: {entry_name}")
                for i, label in enumerate(widgets['labels']):
                    try:
                        self.original_sizes[label] = {
                            'font': label.cget('font') if hasattr(label, 'cget') else ("Segoe UI", 10, "bold")
                        }
                    except:
                        self.original_sizes[label] = {'font': ("Segoe UI", 10, "bold")}
                    label.bind("<Button-1>", lambda e, w=label: self.select_widget_for_manipulation(w, "Label"))
                    label.bind("<B1-Motion>", self.on_widget_drag)
                    label.bind("<ButtonRelease-1>", self.on_widget_release)
                    label.bind("<Enter>", lambda e, w=label: self.on_widget_hover(w))
                    label.bind("<Leave>", lambda e, w=label: self.on_widget_leave(w))
                    logging.info(f"Added bindings to label {i}")
                if widgets['treeview']:
                    tree = widgets['treeview']
                    try:
                        self.original_sizes[tree] = {
                            'height': tree.cget('height') if hasattr(tree, 'cget') else 12
                        }
                    except:
                        self.original_sizes[tree] = {'height': 12}
                    tree.bind("<Button-1>", lambda e, w=tree: self.select_widget_for_manipulation(w, "Table"))
                    tree.bind("<B1-Motion>", self.on_widget_drag)
                    tree.bind("<ButtonRelease-1>", self.on_widget_release)
                    tree.bind("<Enter>", lambda e, w=tree: self.on_widget_hover(w))
                    tree.bind("<Leave>", lambda e, w=tree: self.on_widget_leave(w))
                    logging.info("Added bindings to treeview")
                logging.info("Direct field manipulation enabled successfully")
        except Exception as e:
            logging.error(f"Failed to enable direct field manipulation: {e}")

    def select_widget_for_manipulation(self, widget, widget_type):
        if getattr(self, 'current_user', None) != 'ROOT':
            return
        try:
            if self.selected_widget:
                self.clear_widget_selection()
            self.selected_widget = widget
            self.selected_widget_type = widget_type
            if widget_type in ["Entry", "Combobox"]:
                widget.configure(background="#E8F4FD")
            elif widget_type == "Label":
                widget.configure(background="#E8F4FD", relief="solid", borderwidth=1)
            elif widget_type == "Table":
                try:
                    widget.configure(style="Selected.Treeview")
                except:
                    widget.configure(relief="solid", borderwidth=2)
            widget_name = self.get_widget_display_name(widget)
            if hasattr(self, 'status_label') and self.status_label:
                self.status_label.configure(
                    text=f"فیلد انتخاب‌شده: {widget_name} - برای تغییر اندازه کشیدن کنید",
                    foreground="#27AE60"
                )
            self.drag_start = widget.winfo_pointerxy()
            self.show_info_toast(f"فیلد {widget_name} انتخاب شد - کشیدن برای تغییر اندازه")
            logging.info(f"Selected widget for manipulation: {widget_name} ({widget_type})")
        except Exception as e:
            logging.error(f"Failed to select widget for manipulation: {e}")

    def clear_widget_selection(self):
        try:
            if self.selected_widget:
                if self.selected_widget_type in ["Entry", "Combobox"]:
                    self.selected_widget.configure(background="white")
                elif self.selected_widget_type == "Label":
                    self.selected_widget.configure(background="", relief="", borderwidth=0)
                elif self.selected_widget_type == "Table":
                    try:
                        self.selected_widget.configure(style="TTreeview")
                    except:
                        self.selected_widget.configure(relief="", borderwidth=0)
                self.selected_widget = None
                self.selected_widget_type = None
                self.drag_start = None
                self.resize_mode = None
                if hasattr(self, 'status_label') and self.status_label:
                    self.status_label.configure(
                        text="هیچ فیلدی انتخاب نشده است",
                        foreground="#E74C3C"
                    )
        except Exception as e:
            logging.error(f"Failed to clear widget selection: {e}")

    def on_widget_hover(self, widget):
        try:
            if widget != self.selected_widget:
                if isinstance(widget, (ttk.Entry, ttk.Combobox)):
                    widget.configure(background="#F0F8FF")
                elif isinstance(widget, ttk.Label):
                    widget.configure(background="#F0F8FF")
                elif isinstance(widget, ttk.Treeview):
                    widget.configure(relief="solid", borderwidth=1)
        except Exception as e:
            logging.error(f"Failed to handle widget hover: {e}")

    def on_widget_leave(self, widget):
        try:
            if widget != self.selected_widget:
                if isinstance(widget, (ttk.Entry, ttk.Combobox)):
                    widget.configure(background="white")
                elif isinstance(widget, ttk.Label):
                    widget.configure(background="")
                elif isinstance(widget, ttk.Treeview):
                    widget.configure(relief="", borderwidth=0)
        except Exception as e:
            logging.error(f"Failed to handle widget leave: {e}")

    def on_widget_drag(self, event):
        try:
            if not self.selected_widget or not self.drag_start:
                return
            current_pos = event.widget.winfo_pointerxy()
            delta_x = current_pos[0] - self.drag_start[0]
            delta_y = current_pos[1] - self.drag_start[1]
            if not self.resize_mode:
                if abs(delta_x) > abs(delta_y):
                    self.resize_mode = "width"
                else:
                    self.resize_mode = "height"
            if self.resize_mode == "width" and self.selected_widget_type in ["Entry", "Combobox"]:
                try:
                    current_width = self.selected_widget.cget('width') if hasattr(self.selected_widget, 'cget') else 8
                    width_change = delta_x // 5
                    new_width = max(3, min(50, current_width + width_change))
                    self.selected_widget.configure(width=new_width)
                    widget_id = id(self.selected_widget)
                    if widget_id not in self.field_settings:
                        self.field_settings[widget_id] = {}
                    self.field_settings[widget_id]['width'] = new_width
                    if hasattr(self, 'status_label') and self.status_label:
                        self.status_label.configure(text=f"عرض فیلد: {new_width}")
                    logging.info(f"Resized entry width to: {new_width}")
                except Exception as e:
                    logging.error(f"Failed to resize entry width: {e}")
            elif self.resize_mode == "height" and self.selected_widget_type == "Table":
                try:
                    current_height = self.selected_widget.cget('height') if hasattr(self.selected_widget, 'cget') else 12
                    height_change = delta_y // 5
                    new_height = max(3, min(50, current_height + height_change))
                    self.selected_widget.configure(height=new_height)
                    widget_id = id(self.selected_widget)
                    if widget_id not in self.field_settings:
                        self.field_settings[widget_id] = {}
                    self.field_settings[widget_id]['height'] = new_height
                    if hasattr(self, 'status_label') and self.status_label:
                        self.status_label.configure(text=f"ارتفاع جدول: {new_height}")
                    logging.info(f"Resized table height to: {new_height}")
                except Exception as e:
                    logging.error(f"Failed to resize table height: {e}")
            self.drag_start = current_pos
        except Exception as e:
            logging.error(f"Failed to handle widget drag: {e}")

    def on_widget_release(self, event):
        try:
            if self.selected_widget:
                self.resize_mode = None
                self.drag_start = None
                widget_name = self.get_widget_display_name(self.selected_widget)
                self.show_success_toast(f"تغییرات فیلد {widget_name} اعمال شد")
        except Exception as e:
            logging.error(f"Failed to handle widget release: {e}")

    def get_widget_display_name(self, widget):
        try:
            if hasattr(widget, 'cget'):
                try:
                    text = widget.cget('text')
                    if text and len(text.strip()) > 0:
                        return text.strip()
                except:
                    pass
                try:
                    placeholder = widget.cget('placeholder')
                    if placeholder:
                        return placeholder
                except:
                    pass
            if isinstance(widget, ttk.Entry):
                return "فیلد ورودی"
            elif isinstance(widget, ttk.Combobox):
                return "فیلد انتخاب"
            elif isinstance(widget, ttk.Label):
                return "برچسب"
            elif isinstance(widget, ttk.Treeview):
                return "جدول"
            else:
                return f"{type(widget).__name__}"
        except Exception as e:
            logging.error(f"Failed to get widget display name: {e}")
            return "فیلد ناشناخته"

    def save_direct_ui_settings(self):
        try:
            settings = {
                "field_settings": self.field_settings,
                "original_sizes": {str(k): v for k, v in self.original_sizes.items()}
            }
            import json
            with open("direct_ui_settings.json", "w", encoding="utf-8") as f:
                json.dump(settings, f, indent=2, ensure_ascii=False)
            self.show_success_toast("تنظیمات فیلدها ذخیره شد!")
            logging.info("Direct UI settings saved")
        except Exception as e:
            self.show_error_toast(f"خطا در ذخیره تنظیمات: {str(e)}")
            logging.error(f"Failed to save direct UI settings: {e}")

    def reset_direct_ui_settings(self):
        try:
            for widget, original_size in self.original_sizes.items():
                try:
                    if 'width' in original_size:
                        widget.configure(width=original_size['width'])
                    if 'font' in original_size:
                        widget.configure(font=original_size['font'])
                    if 'height' in original_size:
                        widget.configure(height=original_size['height'])
                except Exception:
                    pass
            self.field_settings = {}
            self.clear_widget_selection()
            self.show_info_toast("تنظیمات به حالت اصلی بازگردانده شد!")
            logging.info("Direct UI settings reset")
        except Exception as e:
            self.show_error_toast(f"خطا در بازنشانی تنظیمات: {str(e)}")
            logging.error(f"Failed to reset direct UI settings: {e}")

    def close_ui_adjustment_panel(self):
        try:
            if self.ui_adjustment_panel and self.ui_adjustment_panel.winfo_exists():
                self.ui_adjustment_panel.destroy()
                self.ui_adjustment_panel = None
                logging.info("UI adjustment panel closed")
        except Exception as e:
            logging.error(f"Failed to close UI adjustment panel: {e}")

    def show_quick_ui_adjuster(self):
        try:
            self.show_room_entry()
            adjuster_window = tk.Toplevel(self.root)
            adjuster_window.title("🎨 تنظیم سریع UI - ROOT")
            adjuster_window.geometry("400x500")
            adjuster_window.resizable(False, False)
            adjuster_window.transient(self.root)
            adjuster_window.grab_set()
            x = (adjuster_window.winfo_screenwidth() // 2) - (400 // 2)
            y = (adjuster_window.winfo_screenheight() // 2) - (500 // 2)
            adjuster_window.geometry(f"400x500+{x}+{y}")
            main_frame = ttk.Frame(adjuster_window, padding="20")
            main_frame.pack(fill="both", expand=True)
            title_label = ttk.Label(
                main_frame,
                text="🎨 تنظیم سریع UI",
                font=("Segoe UI", 16, "bold"),
                foreground="#2C3E50"
            )
            title_label.pack(pady=(0, 20))
            instruction_text = """
            📋 دستورالعمل ساده:
            1. روی هر فیلد در فرم کلیک کنید
            2. از اسلایدرها برای تنظیم اندازه استفاده کنید
            3. تغییرات فوری اعمال می‌شوند
            4. تنظیمات خودکار ذخیره می‌شوند
            """
            instruction_label = ttk.Label(
                main_frame,
                text=instruction_text,
                font=("Segoe UI", 10),
                foreground="#34495E",
                justify="left"
            )
            instruction_label.pack(pady=(0, 20))
            status_frame = ttk.LabelFrame(main_frame, text="📌 وضعیت انتخاب", padding="10")
            status_frame.pack(fill="x", pady=(0, 20))
            self.quick_status_label = ttk.Label(
                status_frame,
                text="هیچ فیلدی انتخاب نشده است",
                font=("Segoe UI", 10, "bold"),
                foreground="#E74C3C"
            )
            self.quick_status_label.pack()
            controls_frame = ttk.LabelFrame(main_frame, text="🎛️ تنظیمات", padding="10")
            controls_frame.pack(fill="x", pady=(0, 20))
            width_frame = ttk.Frame(controls_frame)
            width_frame.pack(fill="x", pady=5)
            ttk.Label(width_frame, text="عرض فیلد:", font=("Segoe UI", 10)).pack(side="left")
            self.width_var = tk.IntVar(value=8)
            self.width_scale = ttk.Scale(
                width_frame,
                from_=3,
                to=30,
                orient="horizontal",
                variable=self.width_var,
                command=self.on_width_change
            )
            self.width_scale.pack(side="right", fill="x", expand=True, padx=(10, 0))
            height_frame = ttk.Frame(controls_frame)
            height_frame.pack(fill="x", pady=5)
            ttk.Label(height_frame, text="ارتفاع جدول:", font=("Segoe UI", 10)).pack(side="left")
            self.height_var = tk.IntVar(value=12)
            self.height_scale = ttk.Scale(
                height_frame,
                from_=3,
                to=30,
                orient="horizontal",
                variable=self.height_var,
                command=self.on_height_change
            )
            self.height_scale.pack(side="right", fill="x", expand=True, padx=(10, 0))
            font_frame = ttk.Frame(controls_frame)
            font_frame.pack(fill="x", pady=5)
            ttk.Label(font_frame, text="اندازه فونت:", font=("Segoe UI", 10)).pack(side="left")
            self.font_var = tk.IntVar(value=10)
            self.font_scale = ttk.Scale(
                font_frame,
                from_=8,
                to=16,
                orient="horizontal",
                variable=self.font_var,
                command=self.on_font_change
            )
            self.font_scale.pack(side="right", fill="x", expand=True, padx=(10, 0))
            buttons_frame = ttk.Frame(main_frame)
            buttons_frame.pack(fill="x", pady=(20, 0))
            ttk.Button(
                buttons_frame,
                text="🔄 بازنشانی همه",
                command=lambda: self.reset_all_ui_settings(adjuster_window),
                style="Warning.TButton"
            ).pack(side="left", padx=(0, 10))
            ttk.Button(
                buttons_frame,
                text="✅ بستن",
                command=adjuster_window.destroy,
                style="Success.TButton"
            ).pack(side="right")
            self.quick_adjuster_window = adjuster_window
            self.selected_widget = None
            self.selected_widget_type = None
            self.enable_quick_widget_selection()
            self.show_success_toast("ابزار تنظیم سریع UI فعال شد!")
            logging.info("Quick UI adjuster opened")
        except Exception as e:
            self.show_error_toast(f"خطا در باز کردن تنظیم‌کننده: {str(e)}")
            logging.error(f"Failed to open quick UI adjuster: {e}")

    def enable_quick_widget_selection(self):
        try:
            if hasattr(self, 'room_entry_form') and self.room_entry_form:
                widgets = self.get_room_form_widgets()
                for entry_name, entry in widgets['entries'].items():
                    if isinstance(entry, (ttk.Entry, ttk.Combobox)):
                        entry.bind("<Button-1>", lambda e, w=entry: self.select_widget_quick(w, "Entry"))
                for label in widgets['labels']:
                    label.bind("<Button-1>", lambda e, w=label: self.select_widget_quick(w, "Label"))
                if widgets['treeview']:
                    widgets['treeview'].bind("<Button-1>", lambda e, w=widgets['treeview']: self.select_widget_quick(w, "Table"))
                logging.info("Quick widget selection enabled")
        except Exception as e:
            logging.error(f"Failed to enable quick widget selection: {e}")

    def select_widget_quick(self, widget, widget_type):
        try:
            if self.selected_widget:
                self.clear_quick_selection()
            self.selected_widget = widget
            self.selected_widget_type = widget_type
            if widget_type in ["Entry", "Combobox"]:
                widget.configure(background="#E8F4FD")
            elif widget_type == "Label":
                widget.configure(background="#E8F4FD", relief="solid", borderwidth=1)
            elif widget_type == "Table":
                widget.configure(relief="solid", borderwidth=2)
            widget_name = self.get_widget_display_name(widget)
            if hasattr(self, 'quick_status_label'):
                self.quick_status_label.configure(
                    text=f"انتخاب شده: {widget_name}",
                    foreground="#27AE60"
                )
            if widget_type in ["Entry", "Combobox"]:
                try:
                    current_width = widget.cget('width') if hasattr(widget, 'cget') else 8
                    self.width_var.set(current_width)
                    self.width_scale.configure(state="normal")
                    self.height_scale.configure(state="disabled")
                except:
                    pass
            elif widget_type == "Table":
                try:
                    current_height = widget.cget('height') if hasattr(widget, 'cget') else 12
                    self.height_var.set(current_height)
                    self.width_scale.configure(state="disabled")
                    self.height_scale.configure(state="normal")
                except:
                    pass
            self.show_info_toast(f"فیلد {widget_name} انتخاب شد")
            logging.info(f"Selected widget for quick adjustment: {widget_name}")
        except Exception as e:
            logging.error(f"Failed to select widget for quick adjustment: {e}")

    def clear_quick_selection(self):
        try:
            if self.selected_widget:
                if self.selected_widget_type in ["Entry", "Combobox"]:
                    self.selected_widget.configure(background="white")
                elif self.selected_widget_type == "Label":
                    self.selected_widget.configure(background="", relief="", borderwidth=0)
                elif self.selected_widget_type == "Table":
                    self.selected_widget.configure(relief="", borderwidth=0)
                self.selected_widget = None
                self.selected_widget_type = None
                if hasattr(self, 'quick_status_label'):
                    self.quick_status_label.configure(
                        text="هیچ فیلدی انتخاب نشده است",
                        foreground="#E74C3C"
                    )
                self.width_scale.configure(state="disabled")
                self.height_scale.configure(state="disabled")
        except Exception as e:
            logging.error(f"Failed to clear quick selection: {e}")

    def on_width_change(self, value):
        try:
            if self.selected_widget and self.selected_widget_type in ["Entry", "Combobox"]:
                new_width = int(float(value))
                self.selected_widget.configure(width=new_width)
                widget_id = id(self.selected_widget)
                if not hasattr(self, 'quick_field_settings'):
                    self.quick_field_settings = {}
                if widget_id not in self.quick_field_settings:
                    self.quick_field_settings[widget_id] = {}
                self.quick_field_settings[widget_id]['width'] = new_width
                self.save_quick_settings()
        except Exception as e:
            logging.error(f"Failed to change width: {e}")

    def on_height_change(self, value):
        try:
            if self.selected_widget and self.selected_widget_type == "Table":
                new_height = int(float(value))
                self.selected_widget.configure(height=new_height)
                widget_id = id(self.selected_widget)
                if not hasattr(self, 'quick_field_settings'):
                    self.quick_field_settings = {}
                if widget_id not in self.quick_field_settings:
                    self.quick_field_settings[widget_id] = {}
                self.quick_field_settings[widget_id]['height'] = new_height
                self.save_quick_settings()
        except Exception as e:
            logging.error(f"Failed to change height: {e}")

    def on_font_change(self, value):
        try:
            if self.selected_widget:
                new_font_size = int(float(value))
                if self.selected_widget_type in ["Entry", "Combobox"]:
                    current_font = self.selected_widget.cget('font') if hasattr(self.selected_widget, 'cget') else ("Segoe UI", 10)
                    if isinstance(current_font, str):
                        new_font = ("Segoe UI", new_font_size)
                    else:
                        new_font = (current_font[0], new_font_size)
                    self.selected_widget.configure(font=new_font)
                elif self.selected_widget_type == "Label":
                    current_font = self.selected_widget.cget('font') if hasattr(self.selected_widget, 'cget') else ("Segoe UI", 10, "bold")
                    if isinstance(current_font, str):
                        new_font = ("Segoe UI", new_font_size, "bold")
                    else:
                        new_font = (current_font[0], new_font_size, current_font[2] if len(current_font) > 2 else "normal")
                    self.selected_widget.configure(font=new_font)
                widget_id = id(self.selected_widget)
                if not hasattr(self, 'quick_field_settings'):
                    self.quick_field_settings = {}
                if widget_id not in self.quick_field_settings:
                    self.quick_field_settings[widget_id] = {}
                self.quick_field_settings[widget_id]['font_size'] = new_font_size
                self.save_quick_settings()
        except Exception as e:
            logging.error(f"Failed to change font size: {e}")

    def save_quick_settings(self):
        try:
            if hasattr(self, 'quick_field_settings'):
                import json
                with open("quick_ui_settings.json", "w", encoding="utf-8") as f:
                    json.dump(self.quick_field_settings, f, indent=2, ensure_ascii=False)
                logging.info("Quick UI settings auto-saved")
        except Exception as e:
            logging.error(f"Failed to save quick settings: {e}")

    def reset_all_ui_settings(self, window):
        try:
            self.clear_quick_selection()
            if hasattr(self, 'room_entry_form') and self.room_entry_form:
                widgets = self.get_room_form_widgets()
                for entry in widgets['entries'].values():
                    if isinstance(entry, (ttk.Entry, ttk.Combobox)):
                        entry.configure(width=8, font=("Segoe UI", 10))
                for label in widgets['labels']:
                    label.configure(font=("Segoe UI", 10, "bold"))
                if widgets['treeview']:
                    widgets['treeview'].configure(height=12)
            self.quick_field_settings = {}
            self.save_quick_settings()
            self.show_success_toast("همه تنظیمات به حالت پیش‌فرض بازگردانده شد!")
            logging.info("All UI settings reset to default")
            window.destroy()
        except Exception as e:
            self.show_error_toast(f"خطا در بازنشانی تنظیمات: {str(e)}")
            logging.error(f"Failed to reset UI settings: {e}")

    def show_simple_ui_editor(self):
        try:
            editor_window = tk.Toplevel(self.root)
            editor_window.title("🎨 ویرایشگر ساده UI - ROOT")
            editor_window.geometry("600x700")
            editor_window.resizable(True, True)
            editor_window.transient(self.root)
            editor_window.grab_set()
            x = (editor_window.winfo_screenwidth() // 2) - (600 // 2)
            y = (editor_window.winfo_screenheight() // 2) - (700 // 2)
            editor_window.geometry(f"600x700+{x}+{y}")
            main_frame = ttk.Frame(editor_window, padding="20")
            main_frame.pack(fill="both", expand=True)
            title_label = ttk.Label(
                main_frame,
                text="🎨 ویرایشگر ساده UI",
                font=("Segoe UI", 18, "bold"),
                foreground="#2C3E50"
            )
            title_label.pack(pady=(0, 20))
            instruction_text = """
            📋 دستورالعمل ساده:
            
            🖱️ انتخاب فیلد: روی هر فیلد کلیک کنید
            📏 تغییر اندازه: از اسلایدرها استفاده کنید
            ✏️ تغییر نام: در فیلد متن نام جدید را بنویسید
            🎯 اعمال تغییرات: دکمه "اعمال" را کلیک کنید
            🔄 بازنشانی: دکمه "بازنشانی" را کلیک کنید
            """
            instruction_label = ttk.Label(
                main_frame,
                text=instruction_text,
                font=("Segoe UI", 11),
                foreground="#34495E",
                justify="left"
            )
            instruction_label.pack(pady=(0, 20))
            info_frame = ttk.LabelFrame(main_frame, text="📌 اطلاعات فیلد انتخاب شده", padding="10")
            info_frame.pack(fill="x", pady=(0, 20))
            self.field_info_label = ttk.Label(
                info_frame,
                text="هیچ فیلدی انتخاب نشده است",
                font=("Segoe UI", 11, "bold"),
                foreground="#E74C3C"
            )
            self.field_info_label.pack()
            name_frame = ttk.LabelFrame(main_frame, text="✏️ تغییر نام فیلد", padding="10")
            name_frame.pack(fill="x", pady=(0, 20))
            self.field_name_var = tk.StringVar()
            self.field_name_entry = ttk.Entry(
                name_frame,
                textvariable=self.field_name_var,
                font=("Segoe UI", 11),
                width=40
            )
            self.field_name_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
            ttk.Button(
                name_frame,
                text="تغییر نام",
                command=self.change_field_name,
                style="Primary.TButton"
            ).pack(side="right")
            size_frame = ttk.LabelFrame(main_frame, text="📏 تنظیم اندازه", padding="10")
            size_frame.pack(fill="x", pady=(0, 20))
            width_frame = ttk.Frame(size_frame)
            width_frame.pack(fill="x", pady=5)
            ttk.Label(width_frame, text="عرض:", font=("Segoe UI", 11)).pack(side="left")
            self.width_var = tk.IntVar(value=10)
            self.width_scale = ttk.Scale(
                width_frame,
                from_=5,
                to=50,
                orient="horizontal",
                variable=self.width_var,
                command=self.on_width_change_simple
            )
            self.width_scale.pack(side="right", fill="x", expand=True, padx=(10, 0))
            height_frame = ttk.Frame(size_frame)
            height_frame.pack(fill="x", pady=5)
            ttk.Label(height_frame, text="ارتفاع:", font=("Segoe UI", 11)).pack(side="left")
            self.height_var = tk.IntVar(value=15)
            self.height_scale = ttk.Scale(
                height_frame,
                from_=5,
                to=50,
                orient="horizontal",
                variable=self.height_var,
                command=self.on_height_change_simple
            )
            self.height_scale.pack(side="right", fill="x", expand=True, padx=(10, 0))
            font_frame = ttk.Frame(size_frame)
            font_frame.pack(fill="x", pady=5)
            ttk.Label(font_frame, text="اندازه فونت:", font=("Segoe UI", 11)).pack(side="left")
            self.font_var = tk.IntVar(value=10)
            self.font_scale = ttk.Scale(
                font_frame,
                from_=8,
                to=20,
                orient="horizontal",
                variable=self.font_var,
                command=self.on_font_change_simple
            )
            self.font_scale.pack(side="right", fill="x", expand=True, padx=(10, 0))
            button_frame = ttk.Frame(main_frame)
            button_frame.pack(fill="x", pady=(20, 0))
            ttk.Button(
                button_frame,
                text="✅ اعمال تغییرات",
                command=self.apply_changes,
                style="Success.TButton"
            ).pack(side="left", padx=(0, 10))
            ttk.Button(
                button_frame,
                text="🔄 بازنشانی",
                command=self.reset_changes,
                style="Warning.TButton"
            ).pack(side="left", padx=(0, 10))
            ttk.Button(
                button_frame,
                text="💾 ذخیره تنظیمات",
                command=self.save_simple_settings,
                style="Primary.TButton"
            ).pack(side="left", padx=(0, 10))
            ttk.Button(
                button_frame,
                text="❌ بستن",
                command=editor_window.destroy,
                style="Danger.TButton"
            ).pack(side="right")
            self.simple_editor_window = editor_window
            self.selected_widget = None
            self.selected_widget_type = None
            self.original_widget_name = None
            self.enable_simple_field_selection()
            self.show_success_toast("ویرایشگر ساده UI فعال شد!")
            logging.info("Simple UI editor opened")
        except Exception as e:
            self.show_error_toast(f"خطا در باز کردن ویرایشگر: {str(e)}")
            logging.error(f"Failed to open simple UI editor: {e}")

    def enable_simple_field_selection(self):
        try:
            if hasattr(self, 'room_entry_form') and self.room_entry_form:
                widgets = self.get_room_form_widgets()
                for entry_name, entry in widgets['entries'].items():
                    if isinstance(entry, (ttk.Entry, ttk.Combobox)):
                        entry.bind("<Button-1>", lambda e, w=entry, n=entry_name: self.select_field_simple(w, "Entry", n))
                for i, label in enumerate(widgets['labels']):
                    label_text = label.cget('text') if hasattr(label, 'cget') else f"Label_{i}"
                    label.bind("<Button-1>", lambda e, w=label, n=label_text: self.select_field_simple(w, "Label", n))
                if widgets['treeview']:
                    widgets['treeview'].bind("<Button-1>", lambda e, w=widgets['treeview']: self.select_field_simple(w, "Table", "جدول"))
                logging.info("Simple field selection enabled")
        except Exception as e:
            logging.error(f"Failed to enable simple field selection: {e}")

    def select_field_simple(self, widget, widget_type, widget_name):
        try:
            if self.selected_widget:
                self.clear_simple_selection()
            self.selected_widget = widget
            self.selected_widget_type = widget_type
            self.original_widget_name = widget_name
            if widget_type in ["Entry", "Combobox"]:
                widget.configure(background="#E8F4FD")
            elif widget_type == "Label":
                widget.configure(background="#E8F4FD", relief="solid", borderwidth=1)
            elif widget_type == "Table":
                widget.configure(relief="solid", borderwidth=2)
            if hasattr(self, 'field_info_label'):
                self.field_info_label.configure(
                    text=f"انتخاب شده: {widget_name}",
                    foreground="#27AE60"
                )
            self.field_name_var.set(widget_name)
            if widget_type in ["Entry", "Combobox"]:
                try:
                    current_width = widget.cget('width') if hasattr(widget, 'cget') else 10
                    self.width_var.set(current_width)
                    self.width_scale.configure(state="normal")
                    self.height_scale.configure(state="disabled")
                except:
                    pass
            elif widget_type == "Table":
                try:
                    current_height = widget.cget('height') if hasattr(widget, 'cget') else 15
                    self.height_var.set(current_height)
                    self.width_scale.configure(state="disabled")
                    self.height_scale.configure(state="normal")
                except:
                    pass
            self.show_info_toast(f"فیلد {widget_name} انتخاب شد")
            logging.info(f"Selected field for simple editing: {widget_name}")
        except Exception as e:
            logging.error(f"Failed to select field for simple editing: {e}")

    def clear_simple_selection(self):
        try:
            if self.selected_widget:
                if self.selected_widget_type in ["Entry", "Combobox"]:
                    self.selected_widget.configure(background="white")
                elif self.selected_widget_type == "Label":
                    self.selected_widget.configure(background="", relief="", borderwidth=0)
                elif self.selected_widget_type == "Table":
                    self.selected_widget.configure(relief="", borderwidth=0)
                self.selected_widget = None
                self.selected_widget_type = None
                self.original_widget_name = None
                if hasattr(self, 'field_info_label'):
                    self.field_info_label.configure(
                        text="هیچ فیلدی انتخاب نشده است",
                        foreground="#E74C3C"
                    )
                self.width_scale.configure(state="disabled")
                self.height_scale.configure(state="disabled")
        except Exception as e:
            logging.error(f"Failed to clear simple selection: {e}")

    def on_width_change_simple(self, value):
        try:
            if self.selected_widget and self.selected_widget_type in ["Entry", "Combobox"]:
                new_width = int(float(value))
                self.selected_widget.configure(width=new_width)
        except Exception as e:
            logging.error(f"Failed to change width in simple editor: {e}")

    def on_height_change_simple(self, value):
        try:
            if self.selected_widget and self.selected_widget_type == "Table":
                new_height = int(float(value))
                self.selected_widget.configure(height=new_height)
        except Exception as e:
            logging.error(f"Failed to change height in simple editor: {e}")

    def on_font_change_simple(self, value):
        try:
            if self.selected_widget:
                new_font_size = int(float(value))
                if self.selected_widget_type in ["Entry", "Combobox"]:
                    current_font = self.selected_widget.cget('font') if hasattr(self.selected_widget, 'cget') else ("Segoe UI", 10)
                    if isinstance(current_font, str):
                        new_font = ("Segoe UI", new_font_size)
                    else:
                        new_font = (current_font[0], new_font_size)
                    self.selected_widget.configure(font=new_font)
                elif self.selected_widget_type == "Label":
                    current_font = self.selected_widget.cget('font') if hasattr(self.selected_widget, 'cget') else ("Segoe UI", 10, "bold")
                    if isinstance(current_font, str):
                        new_font = ("Segoe UI", new_font_size, "bold")
                    else:
                        new_font = (current_font[0], new_font_size, current_font[2] if len(current_font) > 2 else "normal")
                    self.selected_widget.configure(font=new_font)
        except Exception as e:
            logging.error(f"Failed to change font size in simple editor: {e}")

    def change_field_name(self):
        try:
            if self.selected_widget and self.selected_widget_type == "Label" and self.original_widget_name:
                new_name = self.field_name_var.get().strip()
                if new_name and new_name != self.original_widget_name:
                    self.selected_widget.configure(text=new_name)
                    self.show_success_toast(f"نام فیلد به {new_name} تغییر یافت")
                    logging.info(f"Changed label name from {self.original_widget_name} to {new_name}")
                else:
                    self.show_warning_toast("نام جدید باید متفاوت باشد!")
            else:
                self.show_error_toast("فقط برچسب‌ها قابل تغییر نام هستند!")
        except Exception as e:
            logging.error(f"Failed to change field name: {e}")
            self.show_error_toast(f"خطا در تغییر نام: {str(e)}")

    def apply_changes(self):
        try:
            if self.selected_widget:
                widget_name = self.get_widget_display_name(self.selected_widget)
                self.show_success_toast(f"تغییرات فیلد {widget_name} اعمال شد")
                logging.info(f"Applied changes to {widget_name}")
            else:
                self.show_warning_toast("هیچ فیلدی انتخاب نشده است!")
        except Exception as e:
            logging.error(f"Failed to apply changes: {e}")
            self.show_error_toast(f"خطا در اعمال تغییرات: {str(e)}")

    def reset_changes(self):
        try:
            if self.selected_widget:
                if self.selected_widget_type in ["Entry", "Combobox"]:
                    self.selected_widget.configure(width=10, font=("Segoe UI", 10))
                elif self.selected_widget_type == "Label":
                    self.selected_widget.configure(text=self.original_widget_name, font=("Segoe UI", 10, "bold"))
                elif self.selected_widget_type == "Table":
                    self.selected_widget.configure(height=15)
                self.clear_simple_selection()
                self.show_info_toast("تغییرات بازنشانی شد!")
                logging.info("Reset changes to selected widget")
            else:
                self.show_warning_toast("هیچ فیلدی انتخاب نشده است!")
        except Exception as e:
            logging.error(f"Failed to reset changes: {e}")
            self.show_error_toast(f"خطا در بازنشانی: {str(e)}")

    def save_simple_settings(self):
        try:
            if hasattr(self, 'room_entry_form') and self.room_entry_form:
                widgets = self.get_room_form_widgets()
                settings = {}
                for entry_name, entry in widgets['entries'].items():
                    if isinstance(entry, (ttk.Entry, ttk.Combobox)):
                        settings[entry_name] = {
                            'width': entry.cget('width') if hasattr(entry, 'cget') else 10,
                            'font': entry.cget('font') if hasattr(entry, 'cget') else ("Segoe UI", 10)
                        }
                for i, label in enumerate(widgets['labels']):
                    label_text = label.cget('text') if hasattr(label, 'cget') else f"Label_{i}"
                    settings[label_text] = {
                        'font': label.cget('font') if hasattr(label, 'cget') else ("Segoe UI", 10, "bold")
                    }
                if widgets['treeview']:
                    settings["جدول"] = {
                        'height': widgets['treeview'].cget('height') if hasattr(widgets['treeview'], 'cget') else 15
                    }
                import json
                with open("simple_ui_settings.json", "w", encoding="utf-8") as f:
                    json.dump(settings, f, indent=2, ensure_ascii=False)
                self.show_success_toast("تنظیمات ذخیره شد!")
                logging.info("Simple UI settings saved")
        except Exception as e:
            logging.error(f"Failed to save simple settings: {e}")
            self.show_error_toast(f"خطا در ذخیره تنظیمات: {str(e)}")