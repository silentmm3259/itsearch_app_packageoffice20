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
from loggerx import log_and_show
import logging
import sys
import tkinter

def tk_error_handler(type, value, tb):
    import traceback
    msg = f"Tkinter callback error: {value}"
    log_and_show(msg, level="error", show_type=None)
    logging.error(msg)
    try:
        with open("logs/app.log", "a", encoding="utf-8") as f:
            f.write(msg + "\n" + "".join(traceback.format_exception(type, value, tb)) + "\n")
    except Exception:
        pass

# ثبت خطاهای رخ‌داده در callbackهای Tkinter
# این خط باید بعد از تعریف log_and_show باشد
# اما برای اطمینان اینجا هم قرار می‌گیرد
try:
    tkinter.Tk.report_callback_exception = staticmethod(tk_error_handler)
except Exception:
    pass

def import_user_management():
    try:
        from enhanced_user_manager import show_enhanced_user_management_frame, EnhancedUserManagementFrame, EnhancedUserManager
        globals()['show_enhanced_user_management_frame'] = show_enhanced_user_management_frame
        globals()['EnhancedUserManagementFrame'] = EnhancedUserManagementFrame
        globals()['EnhancedUserManager'] = EnhancedUserManager
    except Exception as e:
        msg = f"Error importing user management: {str(e)}"
        log_and_show(msg, level="error", show_type=None)
        logging.error(msg)
        try:
            with open("logs/app.log", "a", encoding="utf-8") as f:
                import traceback
                f.write(msg + "\n" + traceback.format_exc() + "\n")
        except Exception:
            pass
        print(msg)
        sys.exit(1)
import_user_management()
from datetime import datetime
from tkinter.filedialog import asksaveasfilename
from ip_range_entry import IPRangeEntryForm  # Add import for IPRangeEntryForm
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

# Initialize security flag
SECURITY_ENABLED = False

# Enhanced message display functions with logging
def show_error_message(title: str, message: str, parent=None, user: str = None):
    """نمایش پیام خطا با ثبت در لاگ"""
    try:
        if ERROR_LOGGING_ENABLED:
            # Use ASCII-safe logging for Windows compatibility
            safe_title = title.encode('ascii', 'ignore').decode('ascii') if title else "Error"
            safe_message = message.encode('ascii', 'ignore').decode('ascii') if message else "Unknown error"
            
            enhanced_log_error(
                title=safe_title,
                message=safe_message,
                severity=ErrorSeverity.MEDIUM,
                component="ui",
                user=user,
                context={"dialog_type": "error", "parent": str(parent) if parent else None}
            )
            log_user_message(
                title=safe_title,
                message=safe_message,
                message_type=MessageType.ERROR,
                user=user,
                user_action="error_dialog_shown"
            )
    except Exception as e:
        logging.error(f"Error in show_error_message: {e}")
    
    messagebox.showerror(title, message, parent=parent)

def show_warning_message(title: str, message: str, parent=None, user: str = None):
    """نمایش پیام هشدار با ثبت در لاگ"""
    try:
        if ERROR_LOGGING_ENABLED:
            # Use ASCII-safe logging for Windows compatibility
            safe_title = title.encode('ascii', 'ignore').decode('ascii') if title else "Warning"
            safe_message = message.encode('ascii', 'ignore').decode('ascii') if message else "Unknown warning"
            
            log_user_message(
                title=safe_title,
                message=safe_message,
                message_type=MessageType.WARNING,
                user=user,
                user_action="warning_dialog_shown",
                context={"dialog_type": "warning", "parent": str(parent) if parent else None}
            )
    except Exception as e:
        logging.error(f"Error in show_warning_message: {e}")
    
    messagebox.showwarning(title, message, parent=parent)

def show_info_message(title: str, message: str, parent=None, user: str = None):
    """نمایش پیام اطلاعات با ثبت در لاگ"""
    try:
        if ERROR_LOGGING_ENABLED:
            # Use ASCII-safe logging for Windows compatibility
            safe_title = title.encode('ascii', 'ignore').decode('ascii') if title else "Info"
            safe_message = message.encode('ascii', 'ignore').decode('ascii') if message else "Unknown info"
            
            log_user_message(
                title=safe_title,
                message=safe_message,
                message_type=MessageType.INFO,
                user=user,
                user_action="info_dialog_shown",
                context={"dialog_type": "info", "parent": str(parent) if parent else None}
            )
    except Exception as e:
        logging.error(f"Error in show_info_message: {e}")
    
    messagebox.showinfo(title, message, parent=parent)

def show_success_message(title: str, message: str, parent=None, user: str = None):
    """نمایش پیام موفقیت با ثبت در لاگ"""
    try:
        if ERROR_LOGGING_ENABLED:
            # Use ASCII-safe logging for Windows compatibility
            safe_title = title.encode('ascii', 'ignore').decode('ascii') if title else "Success"
            safe_message = message.encode('ascii', 'ignore').decode('ascii') if message else "Unknown success"
            
            log_user_message(
                title=safe_title,
                message=safe_message,
                message_type=MessageType.SUCCESS,
                user=user,
                user_action="success_dialog_shown",
                context={"dialog_type": "success", "parent": str(parent) if parent else None}
            )
    except Exception as e:
        logging.error(f"Error in show_success_message: {e}")
    
    messagebox.showinfo(title, message, parent=parent)

def ask_yes_no(title: str, message: str, parent=None, user: str = None) -> bool:
    """نمایش سوال بله/خیر با ثبت در لاگ"""
    if ERROR_LOGGING_ENABLED:
        log_user_message(
            title=title,
            message=message,
            message_type=MessageType.USER_ACTION,
            user=user,
            user_action="yes_no_dialog_shown",
            context={"dialog_type": "question", "parent": str(parent) if parent else None}
        )
    
    result = messagebox.askyesno(title, message, parent=parent)
    
    if ERROR_LOGGING_ENABLED:
        log_user_message(
            title=f"{title} - پاسخ",
            message=f"کاربر پاسخ داد: {'بله' if result else 'خیر'}",
            message_type=MessageType.USER_ACTION,
            user=user,
            user_action="yes_no_dialog_answered",
            context={"answer": result}
        )
    
    return result

# Import new unified authentication system
try:
    from core_auth_system import auth_system
    from backup_system_core import backup_system
    
    # Import other modules if available
    try:
        from database_optimizer import DatabaseOptimizer
        from font_manager import font_manager
        from database_manager import show_root_delete_dialog
        from user_manager import show_user_management_dialog
        from backup_manager import show_backup_dialog
    except ImportError:
        # These modules are optional
        pass
    
    SECURITY_ENABLED = False
    print("✅ New unified authentication system loaded successfully (disabled for fallback)")
    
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
        # Fallback for systems that don't support UTF-8 encoding parameter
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
        import sys
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    
    # Add handlers to loggers
    for logger in [itsearch_logger, error_logger, user_logger, db_logger]:
        # Remove any existing handlers
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
        
        # Add new handlers
        logger.addHandler(file_handler)
        logger.addHandler(error_handler)
        logger.addHandler(console_handler)
    
    itsearch_logger.info("Logging system initialized")
    
except Exception as e:
    print(f"Error initializing logging: {e}")
    # Fallback to basic logging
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
    import logging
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
        self.entries = {}  # Store search entries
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
                self.custom_font = font_manager.get_persian_font(12)
                self.title_font = font_manager.get_persian_font(10, "bold")
                # Configure ttk styles
                font_manager.configure_style_fonts(self.style)
            else:
                # Fallback to basic fonts
                self.custom_font = Font(family="Vazir", size=12)
                self.title_font = Font(family="Vazir", size=10, weight="bold")
                
        except Exception as e:
            # Ultimate fallback
            self.custom_font = Font(family="Arial", size=12)
            self.title_font = Font(family="Arial", size=10, weight="bold")
            log_error(error_logger, "font_init_error", f"Font initialization failed, using fallback: {e}", {"function": "_initialize_fonts", "traceback": traceback.format_exc()})
            logging.warning(f"Font initialization failed, using fallback: {e}")

    def setup_logging(self):
        """Setup logging configuration"""
        try:
            # This method is called from __init__ but logging is already configured globally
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
        # Modern Success Button
        self.style.configure(
            "Success.TButton",
            font=("Arial", 12, "bold"),
            foreground="white",
            background="#27AE60",
            padding=8,
            relief="flat",
            borderwidth=0,
        )
        self.style.map(
            "Success.TButton",
            background=[("active", "#229954"), ("pressed", "#1E8449")],
            relief=[("active", "flat"), ("pressed", "flat")],
            foreground=[("active", "white"), ("pressed", "white")],
        )
        
        # Modern Danger Button
        self.style.configure(
            "Danger.TButton",
            font=("Arial", 12, "bold"),
            foreground="white",
            background="#E74C3C",
            padding=8,
            relief="flat",
            borderwidth=0,
        )
        self.style.map(
            "Danger.TButton",
            background=[("active", "#C0392B"), ("pressed", "#A93226")],
            relief=[("active", "flat"), ("pressed", "flat")],
            foreground=[("active", "white"), ("pressed", "white")],
        )
        
        # Modern Primary Button
        self.style.configure(
            "Primary.TButton",
            font=("Arial", 12, "bold"),
            foreground="white",
            background="#3498DB",
            padding=8,
            relief="flat",
            borderwidth=0,
        )
        self.style.map(
            "Primary.TButton",
            background=[("active", "#2980B9"), ("pressed", "#21618C")],
            relief=[("active", "flat"), ("pressed", "flat")],
            foreground=[("active", "white"), ("pressed", "white")],
        )
        
        # Modern Info Button
        self.style.configure(
            "Info.TButton",
            font=("Arial", 12, "bold"),
            foreground="white",
            background="#17A2B8",
            padding=8,
            relief="flat",
            borderwidth=0,
        )
        self.style.map(
            "Info.TButton",
            background=[("active", "#138496"), ("pressed", "#117A8B")],
            relief=[("active", "flat"), ("pressed", "flat")],
            foreground=[("active", "white"), ("pressed", "white")],
        )
        
        # Modern Warning Button
        self.style.configure(
            "Warning.TButton",
            font=("Arial", 12, "bold"),
            foreground="white",
            background="#F39C12",
            padding=8,
            relief="flat",
            borderwidth=0,
        )
        self.style.map(
            "Warning.TButton",
            background=[("active", "#D68910"), ("pressed", "#B7950B")],
            relief=[("active", "flat"), ("pressed", "flat")],
            foreground=[("active", "white"), ("pressed", "white")],
        )
        
        # Modern Labels
        self.style.configure(
            "Custom.TLabel",
            font=("Arial", 11, "bold"),
            foreground="#2C3E50",
            background="white",
            padding=5,
        )
        
        # Modern Entry Style
        self.style.configure(
            "Modern.TEntry",
            fieldbackground="white",
            borderwidth=1,
            relief="solid",
            padding=5,
        )
        
        # Modern Frame Style
        self.style.configure(
            "Modern.TFrame",
            background="#F8F9FA",
            relief="flat",
            borderwidth=0,
        )
        
        # Modern LabelFrame Style
        self.style.configure(
            "Modern.TLabelframe",
            background="#F8F9FA",
            relief="flat",
            borderwidth=1,
            bordercolor="#DEE2E6",
        )
        self.style.configure(
            "Modern.TLabelframe.Label",
            font=("Arial", 12, "bold"),
            foreground="#495057",
            background="#F8F9FA",
        )
        
        # Modern Treeview Style
        self.style.configure(
            "Modern.Treeview",
            background="white",
            foreground="#495057",
            fieldbackground="white",
            borderwidth=1,
            relief="solid",
        )
        self.style.configure(
            "Modern.Treeview.Heading",
            font=("Arial", 10, "bold"),
            background="#E9ECEF",
            foreground="#495057",
            relief="flat",
        )
        self.style.map(
            "Modern.Treeview.Heading",
            background=[("active", "#DEE2E6")],
        )
        
        logging.info("Configured modern ttk styles")

    def update_title(self):
        self.root.title(get_text(self.language, "app_title"))

    def create_database(self):
        try:
            os.makedirs(os.path.dirname(self.DB_NAME), exist_ok=True)
            self.conn = sqlite3.connect(self.DB_NAME)
            cursor = self.conn.cursor()
            
            # Use database optimizer if available
            if SECURITY_ENABLED and hasattr(self, 'db_optimizer'):
                # Optimize database connection
                cursor.execute("PRAGMA journal_mode=WAL")
                cursor.execute("PRAGMA synchronous=NORMAL")
                cursor.execute("PRAGMA cache_size=10000")
                cursor.execute("PRAGMA temp_store=MEMORY")
                logging.info("Database optimized with WAL mode and performance settings")
            cursor.execute("PRAGMA table_info(rooms)")
            columns = [col[1] for col in cursor.fetchall()]
            needs_migration = False
            if columns:
                cursor.execute(
                    "SELECT sql FROM sqlite_master WHERE type='table' AND name='rooms'"
                )
                create_stmt = cursor.fetchone()[0]
                if "room_number TEXT NOT NULL UNIQUE" in create_stmt:
                    needs_migration = True

            if needs_migration:
                cursor.execute(
                    """
                    CREATE TABLE rooms_temp (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        room_number TEXT NOT NULL,
                        switch_number TEXT NOT NULL,
                        port_number INTEGER NOT NULL,
                        data_center_number TEXT,
                        corridor INTEGER NOT NULL,
                        floor INTEGER NOT NULL,
                        photo_path TEXT,
                        UNIQUE(switch_number, port_number)
                    )
                """
                )
                cursor.execute("INSERT INTO rooms_temp SELECT * FROM rooms")
                cursor.execute("DROP TABLE rooms")
                cursor.execute("ALTER TABLE rooms_temp RENAME TO rooms")
                self.conn.commit()
                logging.info("Migrated rooms table to remove UNIQUE(room_number)")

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
            # Enhanced users table with salt for security
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    username TEXT PRIMARY KEY,
                    password_hash TEXT NOT NULL,
                    salt TEXT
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
            # حذف کدهای ایجاد کاربر پیش‌فرض و مدیریت کاربران توسط سیستم احراز هویت
            # (در صورت نیاز به ایجاد کاربر، فقط از core_auth_system استفاده شود)
            required_columns = ["start_ip", "end_ip", "gateway", "allocated_ips"]
            cursor.execute("PRAGMA table_info(hq_info)")
            existing_columns = {col[1] for col in cursor.fetchall()}
            for col in required_columns:
                if col not in existing_columns:
                    try:
                        cursor.execute(f"ALTER TABLE hq_info ADD COLUMN {col} TEXT")
                        if col == "allocated_ips":
                            cursor.execute(
                                "UPDATE hq_info SET allocated_ips = 0 WHERE "
                                "allocated_ips IS NULL"
                            )
                    except sqlite3.OperationalError as e:
                        if "duplicate column name" not in str(e).lower():
                            raise

            # اطمینان از وجود ستون‌های مورد نیاز در ip_ranges
            ip_ranges_required_columns = ["hq_number", "scope_number", "range_prefix"]
            cursor.execute("PRAGMA table_info(ip_ranges)")
            ip_ranges_existing_columns = {col[1] for col in cursor.fetchall()}
            for col in ip_ranges_required_columns:
                if col not in ip_ranges_existing_columns:
                    try:
                        cursor.execute(f"ALTER TABLE ip_ranges ADD COLUMN {col} TEXT")
                    except sqlite3.OperationalError as e:
                        if "duplicate column name" not in str(e).lower():
                            raise

            # اطمینان از وجود ستون‌های مورد نیاز در rooms
            rooms_required_columns = [
                "patch_panel", "data_center_number", "photo_path", "switch_number", "port_number", "corridor", "floor"
            ]
            cursor.execute("PRAGMA table_info(rooms)")
            rooms_existing_columns = {col[1] for col in cursor.fetchall()}
            for col in rooms_required_columns:
                if col not in rooms_existing_columns:
                    try:
                        cursor.execute(f"ALTER TABLE rooms ADD COLUMN {col} TEXT")
                    except sqlite3.OperationalError as e:
                        if "duplicate column name" not in str(e).lower():
                            raise
            # Enhanced indexing for better performance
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
            
            # Add new columns to existing datacenters table if they don't exist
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
            
            # Add patch_panel column to existing rooms table if it doesn't exist
            try:
                cursor.execute("ALTER TABLE rooms ADD COLUMN patch_panel TEXT")
                logging.info("Added patch_panel column to rooms table")
            except sqlite3.OperationalError as e:
                if "duplicate column name" not in str(e).lower():
                    logging.error(f"Error adding patch_panel column: {e}")
            
            self.conn.commit()
            logging.info("Database created successfully with enhanced features")
            try:
                log_database_operation("database", "create_database", "Database created or connected", {"db_name": self.DB_NAME})
            except Exception as e:
                logging.error(f"Error logging database creation: {e}")
            if 'itsearch_logger' in globals():
                itsearch_logger.info(f"Database created or connected: {self.DB_NAME}")
        except sqlite3.Error as e:
            error_msg = get_text(self.language, "db_error").format(str(e))
            self.show_error(error_msg)
            logging.error(f"Database creation failed: {str(e)}")
            if self.conn:
                self.conn.close()
                self.conn = None

    def show_import_backup_menu(self):
        try:
            from tkinter import filedialog
            backup_file = filedialog.askopenfilename(
                title="انتخاب فایل بک‌آپ دیتابیس",
                filetypes=[("SQLite DB", "*.db"), ("All Files", "*.*")]
            )
            if not backup_file:
                return
            # سوال از کاربر: جایگزینی کامل یا ادغام
            result = messagebox.askyesno(
                "ایمپورت بک‌آپ",
                "آیا می‌خواهید این بک‌آپ را به عنوان دیتابیس اصلی جایگزین کنید؟ (بله = جایگزین، خیر = ادغام)"
            )
            if result:
                # جایگزینی کامل دیتابیس
                import shutil
                self.conn.close()
                shutil.copy2(backup_file, self.DB_NAME)
                self.conn = sqlite3.connect(self.DB_NAME)
                messagebox.showinfo("ایمپورت موفق", "بک‌آپ با موفقیت جایگزین شد.")
                logging.info(f"Database replaced with backup: {backup_file}")
            else:
                # ادغام رکوردها (مثال: فقط جدول rooms)
                src_conn = sqlite3.connect(backup_file)
                src_cursor = src_conn.cursor()
                dst_cursor = self.conn.cursor()
                src_cursor.execute("SELECT * FROM rooms")
                rows = src_cursor.fetchall()
                for row in rows:
                    try:
                        dst_cursor.execute("INSERT OR IGNORE INTO rooms VALUES (?,?,?,?,?,?,?,?,?)", row)
                    except Exception as e:
                        logging.error(f"Merge error: {e}")
                self.conn.commit()
                src_conn.close()
                messagebox.showinfo("ادغام موفق", "رکوردهای بک‌آپ به دیتابیس فعلی اضافه شد.")
                logging.info(f"Backup merged: {backup_file}")
        except Exception as e:
            messagebox.showerror("خطا در ایمپورت بک‌آپ", str(e))
            logging.error(f"Import backup error: {e}")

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
            # Outer background
            outer_frame = tk.Frame(self.root, bg="#F8F9FA")
            outer_frame.pack(fill="both", expand=True)
            # Shadow effect (simulate with another frame behind)
            shadow = tk.Frame(outer_frame, bg="#D6DBDF")
            shadow.place(relx=0.5, rely=0.5, anchor="center", width=230, height=150, x=3, y=3)
            # Extra compact card frame
            card = tk.Frame(
                outer_frame,
                bg="white",
                bd=2,
                relief="groove",
                highlightthickness=0
            )
            card.place(relx=0.5, rely=0.5, anchor="center", width=280, height=200)
            shadow.place(relx=0.5, rely=0.5, anchor="center", width=290, height=210, x=3, y=3)
            # Username label and entry with icon and green color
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
            # Tooltip for username
            username_entry.bind('<Enter>', lambda e: self.show_temp_tooltip(username_entry, "نام کاربری را وارد کنید (۳ تا ۲۰ کاراکتر)", 5000))
            # Password label and entry with icon and green color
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
            password_entry.insert(0, "admin123")
            # Tooltip for password
            password_entry.bind('<Enter>', lambda e: self.show_temp_tooltip(password_entry, "رمز عبور قوی وارد کنید (حداقل ۸ کاراکتر)", 5000))
            # Modern login button (ttk, styled, with green text)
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
                command=lambda: self.validate_login(
                    username_entry.get(), password_entry.get()
                ),
            )
            login_button.grid(row=2, column=0, columnspan=2, pady=(12, 6), padx=12, sticky="ew")
            # Keyboard enter triggers login
            def on_login_enter(event):
                try:
                    if (username_entry.winfo_exists() and password_entry.winfo_exists()):
                        username = username_entry.get()
                        password = password_entry.get()
                        self.validate_login(username, password)
                except tk.TclError:
                    pass
                except Exception as e:
                    logging.error(f"Error in on_login_enter: {e}")
            username_entry.bind("<Return>", on_login_enter)
            password_entry.bind("<Return>", on_login_enter)
            # Grid config for spacing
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
                # Fallback to simple authentication for ROOT user
                if username.upper() == "ROOT" and password == "ROOT":
                    self.current_user = username
                    self.current_user_role = "ROOT"
                    self.show_main_frame()
                    logging.info(f"User {username} logged in with fallback authentication")
                    return
                else:
                    show_error_message("خطا در ورود", "نام کاربری یا رمز عبور اشتباه است.", user=username)
                    return
                    
            try:
                user = self.auth_system.authenticate_user(username, password)
                if user:
                    if hasattr(user, 'password_changed') and not user.password_changed:
                        self.current_user = username
                        self.current_user_role = getattr(user.role, 'value', 'USER').upper()
                        self.show_force_password_change_dialog()
                        return
                    self.current_user = username
                    self.current_user_role = getattr(user.role, 'value', 'USER').upper()
                    self.show_main_frame()
                    logging.info(f"User {username} ({self.current_user_role}) logged in successfully with unified auth system")
                    if 'user_logger' in globals():
                        log_user_action(user_logger, "login_success", {"username": username, "role": self.current_user_role})
                    if 'itsearch_logger' in globals():
                        itsearch_logger.info(f"User {username} ({self.current_user_role}) logged in successfully")
            except Exception as e:
                error_msg = str(e)
                show_error_message("خطا در ورود", error_msg, user=username)
                logging.warning(f"Authentication failed for {username}: {error_msg}")
                if 'user_logger' in globals():
                    log_user_action(user_logger, "login_failed", {"username": username, "error": error_msg})
                return
        except Exception as e:
            error_msg = get_text(self.language, "db_error").format(str(e))
            self.show_motion_toast(error_msg)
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
            else:
                return "GUEST"
        except Exception as e:
            logging.error(f"Failed to get user role: {e}")
            return "guest"

    def show_force_password_change_dialog(self):
        """نمایش دیالوگ تغییر رمز عبور اجباری"""
        try:
            # پنهان کردن فرم ورود
            for widget in self.root.winfo_children():
                widget.destroy()
            
            # نمایش دیالوگ تغییر رمز عبور
            from force_password_change_dialog import show_force_password_change_dialog
            dialog = show_force_password_change_dialog(
                self.root, 
                self.current_user, 
                self.security_manager, 
                self.language
            )
            
            # انتظار برای بسته شدن دیالوگ
            self.root.wait_window(dialog.dialog)
            
            # پس از تغییر رمز عبور، نمایش منوی اصلی
            self.show_background_only_then_menu()
            
        except Exception as e:
            logging.error(f"Failed to show force password change dialog: {e}")
            # در صورت خطا، نمایش منوی اصلی
            self.show_background_only_then_menu()

    def toggle_language(self):
        try:
            self.language = "fa" if self.language == "en" else "en"
            self.update_title()
            self.show_main_frame()
            self.show_motion_toast(f"زبان به {self.language} تغییر یافت")  # Toast for language change
            logging.info(f"Language toggled to: {self.language}")
        except Exception as e:
            error_msg = get_text(self.language, "form_render_error").format(str(e))
            self.show_motion_toast(error_msg)  # Toast for language change error
            logging.error(f"Failed to toggle language: {str(e)}")

    def ensure_menu_on_top(self):
        if hasattr(self, "menu_frame") and self.menu_frame.winfo_exists():
            self.menu_frame.lift()
        if hasattr(self, "menu_button") and self.menu_button.winfo_exists():
            self.menu_button.lift()
        self.root.update()

    def show_background_only_then_menu(self):
        # Step 1: Show only background image, wait for click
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
            import tkinter.messagebox as messagebox
            messagebox.showerror("خطا در بارگذاری تصویر پس‌زمینه", f"تصویر پس‌زمینه یافت نشد یا خراب است: {image_path}\n{e}")
            logging.error(f"Failed to load background image: {str(e)}")
            pass
        # Bind click event to show menu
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
                import tkinter.messagebox as messagebox
                messagebox.showerror("خطا در بارگذاری تصویر پس‌زمینه", f"تصویر پس‌زمینه یافت نشد یا خراب است: {image_path}\n{e}")
                logging.error(f"Failed to load background image: {str(e)}")
                pass

            # Modern Menu with Icon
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
            # تعریف منوها بر اساس نقش کاربر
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
            else:  # guest user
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
            self.menu_button.lift()
            menu = tk.Menu(self.menu_button, tearoff=0, font=self.custom_font, 
                          bg="#34495E", fg="white", activebackground="#2C3E50", 
                          activeforeground="white", relief="flat", bd=0)
            self.menu_button["menu"] = menu
            # تعریف منوها بر اساس نقش کاربر
            if hasattr(self, 'current_user_role') and self.current_user_role == "ROOT":
                menu_commands = [ 
                    ("🏢", "enter_dc_info", self.show_dc_entry),
                    ("📝", "enter_room_info", self.show_room_entry),
                    ("🌐", "define_ip_range", self.show_ip_range_entry),
                    ("🌍", "change_language", self.toggle_language),
                    ("🚪", "logout", self.logout),
                ]
            elif hasattr(self, 'current_user_role') and self.current_user_role == "admin":
                menu_commands = [ 
                    ("🏢", "enter_dc_info", self.show_dc_entry),
                    ("📝", "enter_room_info", self.show_room_entry),
                    ("🌐", "define_ip_range", self.show_ip_range_entry),
                    ("🌍", "change_language", self.toggle_language),
                    ("🚪", "logout", self.logout),
                ]
            elif hasattr(self, 'current_user_role') and self.current_user_role == "user":
                menu_commands = [
                    ("🏢", "enter_dc_info", lambda: self.show_permission_warning()),
                    ("📝", "enter_room_info", lambda: self.show_permission_warning()),
                    ("🌐", "define_ip_range", lambda: self.show_permission_warning()),
                    ("🔍", "search_edit_room", self.show_room),
                    ("🌍", "change_language", self.toggle_language),
                    ("🚪", "logout", self.logout),
                ]
            elif hasattr(self, 'current_user_role') and self.current_user_role == "guest":
                menu_commands = [
                    ("🏢", "enter_dc_info", lambda: self.show_permission_warning()),
                    ("📝", "enter_room_info", lambda: self.show_permission_warning()),
                    ("🌐", "define_ip_range", lambda: self.show_permission_warning()),
                    ("🔍", "search_edit_room", self.show_room),
                    ("🌍", "change_language", self.toggle_language),
                    ("🚪", "logout", self.logout),
                ]
            else:  # guest user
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
                self,  # Pass app instance for toast notifications
            )
            # اگر نقش guest باشد، دکمه‌های ذخیره، ویرایش، حذف، خروجی PDF و ... را غیرفعال کن
            if hasattr(self, 'current_user_role') and self.current_user_role == "guest":
                self.room_entry_form.disable_non_search_actions()
            
            # Update status bar with room records count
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
        """Get all widgets from the room entry form for manipulation"""
        try:
            widgets = {
                'entries': {},
                'labels': [],
                'treeview': None,
                'frames': []
            }
            
            if hasattr(self, 'room_entry_form') and self.room_entry_form:
                # Get all widgets from the room entry form
                def collect_widgets(parent):
                    try:
                        for child in parent.winfo_children():
                            # Collect entries and comboboxes
                            if isinstance(child, (ttk.Entry, ttk.Combobox)):
                                widget_name = self.get_widget_name(child)
                                widgets['entries'][widget_name] = child
                                logging.info(f"Found entry: {widget_name}")
                            
                            # Collect labels
                            elif isinstance(child, ttk.Label):
                                widgets['labels'].append(child)
                                logging.info(f"Found label: {child.cget('text') if hasattr(child, 'cget') else 'Unknown'}")
                            
                            # Collect treeview
                            elif isinstance(child, ttk.Treeview):
                                widgets['treeview'] = child
                                logging.info("Found treeview")
                            
                            # Collect frames
                            elif isinstance(child, (ttk.Frame, ttk.LabelFrame)):
                                widgets['frames'].append(child)
                            
                            # Recursively collect from child widgets
                            collect_widgets(child)
                    except Exception as e:
                        logging.error(f"Error collecting widgets from {parent}: {e}")
                
                # Start collection from room entry form
                collect_widgets(self.room_entry_form)
                
                # Also try to collect from content_frame if needed
                if not widgets['treeview']:
                    collect_widgets(self.content_frame)
                
                logging.info(f"Collected widgets: {len(widgets['entries'])} entries, {len(widgets['labels'])} labels, treeview: {widgets['treeview'] is not None}")
                
            return widgets
            
        except Exception as e:
            logging.error(f"Failed to get room form widgets: {e}")
            return {'entries': {}, 'labels': [], 'treeview': None, 'frames': []}

    def show_room(self):
        try:
            for widget in self.content_frame.winfo_children():
                widget.destroy()
            self.content_frame.pack_forget()
            self.content_frame.pack(fill="both", expand=True, padx=10, pady=10)

            select_frame = ttk.LabelFrame(
                self.content_frame,
                text=get_text(self.language, "search_room"),
                padding=10,
            )
            select_frame.pack(fill="x", padx=10, pady=5)

            self.condition_label = ttk.Label(
                select_frame,
                text="",
                font=self.custom_font,
                foreground="#2E7D32",
                background="white",
                padding=(0, 5),
            )
            self.condition_label.grid(row=0, column=0, columnspan=2, pady=5)

            condition_texts = {
                "room_number": "110-679" if self.language == "en" else "۱۱۰-۶۷۹",
                "switch_number": (
                    "Non-empty, unique with Port"
                    if self.language == "en"
                    else "غیرخالی، غیرتکراری با پورت"
                ),
                "port_number": "1-48" if self.language == "en" else "۱-۴۸",
                "data_center_number": "1-9" if self.language == "en" else "۱-۹",
                "corridor": "1-7" if self.language == "en" else "۱-۷",
                "floor": "1-6" if self.language == "en" else "۱-۶",
            }

            fields = [
                ("room_number", get_text(self.language, "room_number")),
                ("switch_number", get_text(self.language, "switch_number")),
                ("port_number", get_text(self.language, "port_number")),
                ("data_center_number", get_text(self.language, "data_center_number")),
                ("corridor", get_text(self.language, "corridor")),
                ("floor", get_text(self.language, "floor")),
            ]
            self.entries = {}
            for idx, (field, label_text) in enumerate(fields):
                label = ttk.Label(
                    select_frame,
                    text=label_text,
                    font=self.custom_font,
                    style="Custom.TLabel",
                )
                label.grid(row=idx + 1, column=0, padx=(10, 5), pady=5, sticky="w")
                entry = ttk.Entry(select_frame, font=self.custom_font, width=15)
                entry.grid(row=idx + 1, column=1, padx=(0, 10), pady=5, sticky="w")
                self.entries[field] = entry
                entry.bind(
                    "<FocusIn>",
                    lambda e, f=field: self.show_condition(f, condition_texts),
                )
                entry.bind("<FocusOut>", lambda e: self.clear_condition())
                logging.info(f"Added binding for search field {field}")

            buttons_frame = ttk.Frame(select_frame)
            buttons_frame.grid(row=len(fields) + 1, column=0, columnspan=2, pady=10)

            search_button = ttk.Button(
                buttons_frame,
                text=get_text(self.language, "search"),
                style="Success.TButton",
                command=lambda: self.search_rooms(
                    self.entries["room_number"].get(),
                    self.entries["switch_number"].get(),
                    self.entries["port_number"].get(),
                    self.entries["data_center_number"].get(),
                    self.entries["corridor"].get(),
                    self.entries["floor"].get(),
                ),
            )
            search_button.pack(side="left", padx=5)

            self.edit_button = ttk.Button(
                buttons_frame,
                text=get_text(self.language, "edit"),
                style="Primary.TButton",
                command=self.edit_selected_room,
            )
            self.edit_button.pack(side="left", padx=5)
            self.edit_button.configure(state="disabled")

            self.delete_button = ttk.Button(
                buttons_frame,
                text=get_text(self.language, "delete"),
                style="Danger.TButton",
                command=self.delete_selected_room,
            )
            self.delete_button.pack(side="left", padx=5)
            self.delete_button.configure(state="disabled")

            self.show_map_button = ttk.Button(
                buttons_frame,
                text=get_text(self.language, "show_map"),
                style="Primary.TButton",
                command=self.show_selected_map,
            )
            self.show_map_button.pack(side="left", padx=5)
            self.show_map_button.configure(state="disabled")

            # Add Export PDF button
            self.export_pdf_button = ttk.Button(
                buttons_frame,
                text="خروجی PDF" if self.language == "fa" else "Export PDF",
                style="Primary.TButton",
                command=self.export_search_results_pdf,
            )
            self.export_pdf_button.pack(side="left", padx=5)

            select_frame.grid_columnconfigure(0, weight=0)
            select_frame.grid_columnconfigure(1, weight=1)

            self.result_frame = ttk.LabelFrame(
                self.content_frame, text=get_text(self.language, "table"), padding=10
            )
            self.result_frame.pack(fill="both", expand=True, padx=10, pady=5)

            self.tree = ttk.Treeview(
                self.result_frame,
                columns=(
                    "ID",
                    "Room Number",
                    "Switch Number",
                    "Port Number",
                    "Data Center",
                    "Corridor",
                    "Floor",
                    "Photo Path",
                ),
                show="headings",
                height=8,
            )
            columns = [
                ("ID", 50, "ID"),
                ("Room Number", 100, get_text(self.language, "room_number")),
                ("Switch Number", 120, get_text(self.language, "switch_number")),
                ("Port Number", 80, get_text(self.language, "port_number")),
                ("Data Center", 120, get_text(self.language, "data_center_number")),
                ("Corridor", 80, get_text(self.language, "corridor")),
                ("Floor", 80, get_text(self.language, "floor")),
                ("Photo Path", 150, get_text(self.language, "photo_path")),
            ]
            for col, width, text in columns:
                self.tree.heading(col, text=text)
                self.tree.column(col, width=width, anchor="center")

            self.tree.pack(side="left", fill="both", expand=True)
            y_scrollbar = ttk.Scrollbar(
                self.result_frame, orient="vertical", command=self.tree.yview
            )
            y_scrollbar.pack(side="right", fill="y")
            self.tree.configure(yscrollcommand=y_scrollbar.set)
            x_scrollbar = ttk.Scrollbar(
                self.result_frame, orient="horizontal", command=self.tree.xview
            )
            x_scrollbar.pack(side="bottom", fill="x")
            self.tree.configure(xscrollcommand=x_scrollbar.set)

            self.tree.bind("<<TreeviewSelect>>", lambda e: self.toggle_buttons())
            logging.info("Treeview bindings configured")

            self.ensure_menu_on_top()
            logging.info("Search Room form displayed")
        except Exception as e:
            error_msg = get_text(self.language, "form_render_error").format(str(e))
            self.show_error(error_msg)
            logging.error(f"Failed to display Search Room form: {str(e)}")

    def show_condition(self, field, condition_texts):
        self.condition_label.configure(text=condition_texts[field])

    def clear_condition(self):
        self.condition_label.configure(text="")

    def toggle_buttons(self):
        if self.tree.selection():
            self.edit_button.configure(state="normal")
            self.delete_button.configure(state="normal")
            self.show_map_button.configure(state="normal")
        else:
            self.edit_button.configure(state="disabled")
            self.delete_button.configure(state="disabled")
            self.show_map_button.configure(state="disabled")

    def show_selected_map(self):
        try:
            selected = self.tree.selection()
            if not selected:
                self.show_error(get_text(self.language, "please_select_row"))
                logging.error("No row selected for showing map")
                return
            item = self.tree.item(selected[0])
            row_data = item["values"]
            photo_path = row_data[7] or ""  # Photo Path is the 8th column
            if not photo_path:
                self.show_error(get_text(self.language, "no_photo_path"))
                logging.error(f"No photo path for room ID {row_data[0]}")
                return
            if not os.path.exists(photo_path):
                self.show_error(get_text(self.language, "invalid_photo_path"))
                logging.error(f"Photo path does not exist: {photo_path}")
                return
            map_window = tk.Toplevel(self.root)
            map_window.title(get_text(self.language, "show_map"))
            map_window.geometry("600x400")
            img = Image.open(photo_path)
            img.thumbnail((600, 400), Image.Resampling.BICUBIC)
            photo = ImageTk.PhotoImage(img)
            img_label = tk.Label(map_window, image=photo)
            img_label.image = photo  # Keep a reference
            img_label.pack(fill="both", expand=True)
            logging.info(f"Displayed map for room ID {row_data[0]}: {photo_path}")
        except Exception as e:
            error_msg = get_text(self.language, "form_render_error").format(str(e))
            self.show_error(error_msg)
            logging.error(f"Failed to display map: {str(e)}")

    def search_rooms(
        self, room_number, switch_number, port_number, data_center, corridor, floor
    ):
        try:
            for item in self.tree.get_children():
                self.tree.delete(item)
            conditions = []
            params = []
            from validators import check_room_number

            if room_number.strip():
                valid, error = check_room_number(room_number, None, None, self.language)
                if not valid:
                    error_msg = get_text(self.language, "invalid_input").format(
                        get_text(self.language, "room_number"), error
                    )
                    self.show_error(error_msg)
                    logging.error(f"Invalid room number: {error}")
                    return
                conditions.append("room_number = ?")
                params.append(room_number)
            if switch_number.strip():
                conditions.append("switch_number = ?")
                params.append(switch_number)
            if port_number.strip():
                try:
                    port = int(port_number)
                    if not 1 <= port <= 48:
                        error_msg = get_text(self.language, "invalid_input").format(
                            get_text(self.language, "port_number"), "Must be 1-48"
                        )
                        self.show_error(error_msg)
                        logging.error("Invalid port number")
                        return
                    conditions.append("port_number = ?")
                    params.append(port)
                except ValueError:
                    error_msg = get_text(self.language, "invalid_input").format(
                        get_text(self.language, "port_number"), "Must be a number"
                    )
                    self.show_error(error_msg)
                    logging.error("Invalid port number")
                    return
            if data_center.strip():
                try:
                    dc = int(data_center)
                    if not 1 <= dc <= 9:
                        error_msg = get_text(self.language, "invalid_input").format(
                            get_text(self.language, "data_center_number"), "Must be 1-9"
                        )
                        self.show_error(error_msg)
                        logging.error("Invalid data center number")
                        return
                    conditions.append("data_center_number = ?")
                    params.append(data_center)
                except ValueError:
                    error_msg = get_text(self.language, "invalid_input").format(
                        get_text(self.language, "data_center_number"),
                        "Must be a number",
                    )
                    self.show_error(error_msg)
                    logging.error("Invalid data center number")
                    return
            if corridor.strip():
                try:
                    corr = int(corridor)
                    if not 1 <= corr <= 7:
                        error_msg = get_text(self.language, "invalid_input").format(
                            get_text(self.language, "corridor"), "Must be 1-7"
                        )
                        self.show_error(error_msg)
                        logging.error("Invalid corridor")
                        return
                    conditions.append("corridor = ?")
                    params.append(corr)
                except ValueError:
                    error_msg = get_text(self.language, "invalid_input").format(
                        get_text(self.language, "corridor"), "Must be a number"
                    )
                    self.show_error(error_msg)
                    logging.error("Invalid corridor")
                    return
            if floor.strip():
                try:
                    fl = int(floor)
                    if not 1 <= fl <= 6:
                        error_msg = get_text(self.language, "invalid_input").format(
                            get_text(self.language, "floor"), "Must be 1-6"
                        )
                        self.show_error(error_msg)
                        logging.error("Invalid floor")
                        return
                    conditions.append("floor = ?")
                    params.append(fl)
                except ValueError:
                    error_msg = get_text(self.language, "invalid_input").format(
                        get_text(self.language, "floor"), "Must be a number"
                    )
                    self.show_error(error_msg)
                    logging.error("Invalid floor")
                    return
            query = """
                SELECT id, room_number, switch_number, port_number,
                       data_center_number, corridor, floor, photo_path
                FROM rooms
            """
            if conditions:
                query += " WHERE " + " AND ".join(conditions)
            cursor = self.conn.cursor()
            cursor.execute(query, params)
            results = cursor.fetchall()
            if not results:
                self.show_motion_toast(get_text(self.language, "no_results"))  # Toast for no results
                logging.info("No results found")
                return
            for row in results:
                values = [
                    row[0],
                    row[1],
                    row[2],
                    row[3],
                    row[4] or "",
                    row[5],
                    row[6],
                    row[7] or "",
                ]
                self.tree.insert("", tk.END, values=values, tags=(row[0],))
            self.show_motion_toast(f"{len(results)} نتیجه پیدا شد")  # Toast for successful search
            self.ensure_menu_on_top()
            logging.info(f"Displayed {len(results)} rooms")
        except sqlite3.Error as e:
            error_msg = get_text(self.language, "db_error").format(str(e))
            self.show_error(error_msg)
            logging.error(f"Search rooms failed: {str(e)}")
        except Exception as e:
            error_msg = get_text(self.language, "form_render_error").format(str(e))
            self.show_error(error_msg)
            logging.error(f"Search rooms failed: {str(e)}")

    def edit_selected_room(self):
        try:
            selected = self.tree.selection()
            if not selected:
                self.show_error(get_text(self.language, "please_select_row"))
                logging.error("No row selected for editing")
                return
            item = self.tree.item(selected[0])
            row_data = item["values"]
            room = Room(
                id=row_data[0],
                room_number=row_data[1],
                switch_number=row_data[2],
                port_number=row_data[3],
                data_center_number=row_data[4] or "",
                corridor=row_data[5],
                floor=row_data[6],
                photo_path=row_data[7] or "",
            )
            for widget in self.content_frame.winfo_children():
                widget.destroy()
            edit_form = RoomEditForm(
                self.content_frame,
                self.DB_NAME,
                self.custom_font,
                self.title_font,
                room,
                self.language,
                self.conn,
                self,
            )
            self.menu_button.configure(state="disabled")
            edit_form.bind("<Destroy>", lambda e: self.refresh_form())
            self.ensure_menu_on_top()
            logging.info(f"Editing room ID {row_data[0]}")
        except Exception as e:
            self.menu_button.configure(state="normal")
            error_msg = get_text(self.language, "form_render_error").format(str(e))
            self.show_error(error_msg)
            logging.error(f"Edit room failed: {str(e)}")

    def delete_selected_room(self):
        try:
            selected = self.tree.selection()
            if not selected:
                self.show_error(get_text(self.language, "please_select_row"))
                logging.error("No row selected for deletion")
                return
            item = self.tree.item(selected[0])
            row_data = item["values"]
            room_id = row_data[0]
            confirm = ask_yes_no(
                get_text(self.language, "confirm"),
                get_text(self.language, "confirm_delete").format(row_data[1]),
                icon="warning",
            )
            if not confirm:
                logging.info("Deletion cancelled by user")
                return
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM rooms WHERE id = ?", (room_id,))
            self.conn.commit()
            self.show_motion_toast(get_text(self.language, "delete_success"))  # Toast for successful deletion
            self.refresh_form()
            logging.info(f"Deleted room ID {room_id}")
        except sqlite3.Error as e:
            error_msg = get_text(self.language, "db_error").format(str(e))
            self.show_error(error_msg)
            logging.error(f"Delete room failed: {str(e)}")
        except Exception as e:
            error_msg = get_text(self.language, "form_render_error").format(str(e))
            self.show_error(error_msg)
            logging.error(f"Delete room failed: {str(e)}")

    def refresh_form(self):
        try:
            self.show_room()
            for field, entry in self.entries.items():
                if entry.winfo_exists():
                    entry.delete(0, tk.END)
            self.menu_button.configure(state="normal")
            logging.info("Search form refreshed")
        except Exception as e:
            error_msg = get_text(self.language, "form_render_error").format(str(e))
            self.show_error(error_msg)
            logging.error(f"Refresh form failed: {str(e)}")

    def show_dc_entry(self):
        try:
            for widget in self.content_frame.winfo_children():
                widget.destroy()
            self.content_frame.pack_forget()
            self.content_frame.pack(fill="both", expand=True, padx=10, pady=10)
            from dc_entry import DataCenterEntryForm

            DataCenterEntryForm(
                self.content_frame,
                self.DB_NAME,
                self.custom_font,
                self.title_font,
                self.language,
                self.conn,
            )
            self.ensure_menu_on_top()
            logging.info("DC Entry form displayed")
        except ImportError:
            self.show_error("DC Entry module not available")
            logging.error("Failed to import DataCenterEntryForm")
        except Exception as e:
            error_msg = get_text(self.language, "form_render_error").format(str(e))
            self.show_error(error_msg)
            logging.error(f"Failed to display DC Entry form: {e}")

    def show_ip_reservation(self):
        try:
            for widget in self.content_frame.winfo_children():
                widget.destroy()
            self.content_frame.pack_forget()
            self.content_frame.pack(fill="both", expand=True, padx=10, pady=10)
            from ip_entry import IPReservationForm

            IPReservationForm(
                self.content_frame,
                self.DB_NAME,
                self.custom_font,
                self.title_font,
                self.language,
                self.conn,
            )
            self.ensure_menu_on_top()
            logging.info("IP Reservation form displayed")
        except ImportError:
            self.show_error("IP Reservation module not available")
            logging.error("Failed to import IPReservationForm")
        except Exception as e:
            error_msg = get_text(self.language, "form_render_error").format(str(e))
            self.show_error(error_msg)
            logging.error(f"Failed to display IP Reservation form: {e}")

    def show_ip_range_entry(self):
        try:
            for widget in self.content_frame.winfo_children():
                widget.destroy()
            self.content_frame.pack_forget()
            self.content_frame.pack(fill="both", expand=True, padx=10, pady=10)
            
            self.ip_range_entry_form = IPRangeEntryForm(
                self.content_frame,
                self.DB_NAME,
                self.custom_font,
                self.title_font,
                self.language,
                self.conn,
                self,  # Pass app instance for toast notifications
            )
            
            # Update status bar with IP range records count
            try:
                cursor = self.conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM ip_ranges")
                ip_range_count = cursor.fetchone()[0]
                self.update_records_count(ip_range_count)
                self.update_status_bar(ip_range_count)
            except Exception as e:
                logging.error(f"Error getting IP range count: {e}")
            
            self.ensure_menu_on_top()
            logging.info("IP Range Entry form displayed")
        except Exception as e:
            error_msg = get_text(self.language, "form_render_error").format(str(e))
            self.show_error(error_msg)
            logging.error(f"Failed to display IP Range Entry form: {e}")

    def logout(self):
        try:
            log_user_action(user_logger, "logout", {"user": self.current_user})
            itsearch_logger.info(f"User logged out: {self.current_user}")
            self.show_motion_toast("خروج از سیستم انجام شد")  # Toast for logout
            self.current_user = None
            self.show_login_frame()
            logging.info("User logged out successfully")
        except Exception as e:
            error_msg = get_text(self.language, "form_render_error").format(str(e))
            self.show_motion_toast(error_msg)  # Toast for logout error
            log_error(error_logger, "logout_error", f"Logout error: {str(e)}", {"user": self.current_user})
            itsearch_logger.error(f"Logout error for user {self.current_user}: {str(e)}")

    def export_search_results_pdf(self):
        try:
            if not self.tree.get_children():
                self.show_motion_toast(get_text(self.language, "no_results_for_export"))  # Toast for no results
                return
            
            results = []
            for item in self.tree.get_children():
                values = self.tree.item(item, "values")
                results.append(values)

            filename = f"search_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
            self.generate_pdf_report(filename, results)
            self.show_motion_toast(f"گزارش با موفقیت در {filename} ذخیره شد")  # Toast for successful export
            logging.info(f"PDF report exported successfully: {filename}")
        except Exception as e:
            error_msg = get_text(self.language, "export_error").format(str(e))
            self.show_motion_toast(error_msg)  # Toast for export error
            logging.error(f"Failed to export PDF: {str(e)}")

    def generate_pdf_report(self, filename, results):
        try:
            from reportlab.lib.pagesizes import A4, landscape
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import cm
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            from reportlab.lib import colors

            # Register Persian font if available
            try:
                pdfmetrics.registerFont(TTFont('Persian', 'Vazirmatn-Black.ttf'))
                persian_font = 'Persian'
            except:
                persian_font = 'Helvetica'

            doc = SimpleDocTemplate(filename, pagesize=landscape(A4))
            story = []
            styles = getSampleStyleSheet()

            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                spaceAfter=30,
                alignment=1,
                fontName=persian_font
            )
            title = Paragraph("نتایج جستجو" if self.language == "fa" else "Search Results", title_style)
            story.append(title)
            story.append(Spacer(1, 20))

            # Table headers (مطابق درخواست کاربر)
            if self.language == "fa":
                headers = ['آدرس IP', 'HQ', 'Scope', 'وضعیت', 'نام کاربری', 'نام دپارتمان', 'کد ملی']
            else:
                headers = ['IP Address', 'HQ', 'Scope', 'Status', 'Username', 'Department Name', 'National Code']
            
            table_data = [headers]

            # Extract specific columns from search results
            for row in results:
                # Ensure row has enough columns
                row = list(row) + [""] * (12 - len(row))
                
                # Extract the 7 specific columns as requested:
                # 0: IP Address, 1: HQ, 2: Scope, 6: Status, 8: Username, 9: Department, 10: National Code
                extracted_row = [
                    str(row[0] or ""),   # IP Address
                    str(row[1] or ""),   # HQ
                    str(row[2] or ""),   # Scope
                    str(row[6] or ""),   # Status
                    str(row[8] or ""),   # Username
                    str(row[9] or ""),   # Department Name
                    str(row[10] or "")   # National Code
                ]
                table_data.append(extracted_row)

            # Column widths optimized for 7 columns in landscape A4
            col_widths = [
                3*cm,  # IP Address
                2*cm,  # HQ
                2*cm,  # Scope
                2.5*cm, # Status
                3*cm,  # Username
                3*cm,  # Department Name
                3*cm   # National Code
            ]

            table = Table(table_data, colWidths=col_widths)
            table.setStyle(TableStyle([
                # Header styling
                ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), persian_font),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('TOPPADDING', (0, 0), (-1, 0), 12),
                
                # Data rows styling
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
                ('FONTNAME', (0, 1), (-1, -1), persian_font),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('ALIGN', (0, 1), (-1, -1), 'CENTER'),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                
                # Grid and borders
                ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                ('BOX', (0, 0), (-1, -1), 1, colors.black),
                
                # Alternating row colors
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.lightgrey, colors.white]),
                
                # Word wrapping for long text
                ('WORDWRAP', (0, 0), (-1, -1), True),
            ]))
            
            story.append(table)
            
            # Add summary information
            story.append(Spacer(1, 20))
            summary_text = f"تعداد نتایج: {len(results)}"
            if self.language != "fa":
                summary_text = f"Total Results: {len(results)}"
            
            summary_style = ParagraphStyle(
                'Summary',
                parent=styles['Normal'],
                fontSize=12,
                spaceAfter=10,
                alignment=1,
                fontName=persian_font
            )
            summary = Paragraph(summary_text, summary_style)
            story.append(summary)
            
            # Add timestamp
            from datetime import datetime
            timestamp_text = f"تاریخ گزارش: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            if self.language != "fa":
                timestamp_text = f"Report Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
            
            timestamp = Paragraph(timestamp_text, summary_style)
            story.append(timestamp)
            
            doc.build(story)
            
        except Exception as e:
            logging.error(f"Error generating PDF: {e}")

    def update_status_bar(self, records_count=None, last_update=None):
        """Update status bar with current information"""
        try:
            # Update database status
            if hasattr(self, 'conn') and self.conn:
                self.db_status_label.config(text="🟢 Database: Connected")
            else:
                self.db_status_label.config(text="🔴 Database: Disconnected")
            
            # Update records count
            if records_count is not None:
                self.records_label.config(text=f"📊 Records: {records_count}")
            
            # Update last update time
            if last_update is None:
                from datetime import datetime
                last_update = datetime.now().strftime("%H:%M:%S")
            self.last_update_label.config(text=f"🕒 Last Update: {last_update}")
            
            # Update user info
            if hasattr(self, 'current_user'):
                self.user_label.config(text=f"👤 User: {self.current_user}")
                
        except Exception as e:
            logging.error(f"Error updating status bar: {e}")

    def update_records_count(self, count):
        """Update the records count in status bar"""
        try:
            self.records_label.config(text=f"📊 Records: {count}")
        except Exception as e:
            logging.error(f"Error updating records count: {e}")

    def update_db_status(self, connected=True):
        """Update database connection status"""
        try:
            if connected:
                self.db_status_label.config(text="🟢 Database: Connected")
            else:
                self.db_status_label.config(text="🔴 Database: Disconnected")
        except Exception as e:
            logging.error(f"Error updating database status: {e}")

    def show_root_delete_menu(self):
        """نمایش منوی حذف داده‌ها برای کاربر ROOT"""
        try:
            if self.current_user != "ROOT":
                show_error_message(get_text(self.language, "error"), get_text(self.language, "root_access_error"), user=getattr(self, 'current_user', None))
                return
            
            # نمایش دیالوگ حذف داده‌ها
            show_root_delete_dialog(self.root, self.DB_NAME, self.language)
            
        except Exception as e:
            error_msg = get_text(self.language, "database_manager_error").format(str(e))
            show_error_message(get_text(self.language, "error"), error_msg, user=getattr(self, 'current_user', None))
            logging.error(error_msg)

    def show_root_backup_menu(self):
        """نمایش منوی پشتیبان‌گیری برای کاربر ROOT"""
        try:
            if self.current_user != "ROOT":
                show_error_message(get_text(self.language, "error"), get_text(self.language, "root_access_error"), user=getattr(self, 'current_user', None))
                return
            
            # دریافت محل بک‌آپ‌گیری از کاربر ROOT
            backup_path = self.get_backup_path_from_user()
            if not backup_path:
                return  # کاربر لغو کرده است
            
            # نمایش دیالوگ پشتیبان‌گیری پیشرفته با مسیر سفارشی
            from enhanced_backup_manager import show_enhanced_backup_management
            show_enhanced_backup_management(self.root, self.DB_NAME, self.current_user, backup_path)
            
        except Exception as e:
            error_msg = get_text(self.language, "backup_manager_error").format(str(e))
            show_error_message(get_text(self.language, "error"), error_msg, user=getattr(self, 'current_user', None))
            logging.error(error_msg)
    
    def get_backup_path_from_user(self):
        """دریافت محل بک‌آپ‌گیری از کاربر ROOT"""
        try:
            import tkinter.filedialog as filedialog
            
            # نمایش دیالوگ انتخاب پوشه
            backup_path = filedialog.askdirectory(
                title="انتخاب محل ذخیره بک‌آپ",
                initialdir=os.path.join(os.path.dirname(os.path.abspath(__file__)), "backups")
            )
            
            if backup_path:
                # ایجاد پوشه اگر وجود نداشته باشد
                os.makedirs(backup_path, exist_ok=True)
                show_success_message(
                    "انتخاب محل بک‌آپ", 
                    f"محل بک‌آپ‌گیری انتخاب شد:\n{backup_path}",
                    user=self.current_user
                )
                return backup_path
            else:
                show_info_message(
                    "لغو عملیات", 
                    "انتخاب محل بک‌آپ لغو شد.",
                    user=self.current_user
                )
                return None
                
        except Exception as e:
            error_msg = f"خطا در انتخاب محل بک‌آپ: {str(e)}"
            show_error_message("خطا", error_msg, user=self.current_user)
            logging.error(error_msg)
            return None

    def show_root_user_management(self):
        """نمایش منوی مدیریت کاربران برای کاربر ROOT"""
        try:
            if self.current_user != "ROOT":
                show_error_message(get_text(self.language, "error"), get_text(self.language, "root_access_error"), user=getattr(self, 'current_user', None))
                return
            
            # نمایش دیالوگ مدیریت کاربران پیشرفته
            from enhanced_user_manager import show_enhanced_user_management_frame
            show_enhanced_user_management_frame(self.root, self.DB_NAME, self.current_user)
            
        except Exception as e:
            error_msg = get_text(self.language, "user_management_error").format(str(e))
            show_error_message(get_text(self.language, "error"), error_msg, user=getattr(self, 'current_user', None))
            logging.error(error_msg)

    def show_motion_toast(self, message, toast_type="info", duration=5000):
        """Show a modern toast: slide down from center-top, fade in, colored by type, auto-dismiss after 5s"""
        try:
            # Destroy previous toast if exists
            if hasattr(self, 'motion_toast_frame') and self.motion_toast_frame.winfo_exists():
                self.motion_toast_frame.destroy()
            if hasattr(self, 'motion_toast_shadow') and self.motion_toast_shadow.winfo_exists():
                self.motion_toast_shadow.destroy()

            # Color and icon per type
            if toast_type == "success":
                bg_color = "#e6f9ec"  # Soft green
                fg_color = "#207744"
                icon = "✅"
                border_color = "#4ee44e"
            elif toast_type == "error":
                bg_color = "#ffeaea"  # Soft red
                fg_color = "#b71c1c"
                icon = "❌"
                border_color = "#ff5c5c"
            elif toast_type == "warning":
                bg_color = "#fffbe6"  # Soft yellow
                fg_color = "#bfa100"
                icon = "⚠️"
                border_color = "#ffe066"
            else:
                bg_color = "#e6f0fa"  # Soft blue/gray
                fg_color = "#22577a"
                icon = "💬"
                border_color = "#5bc0ff"

            # Calculate width based on message length (min 320, max 600)
            min_width = 320
            max_width = 600
            char_width = 10
            width = min(max(min_width, len(message) * char_width + 80), max_width)
            height = 60

            window_width = self.root.winfo_width()
            x_center = (window_width - width) // 2
            y_start = 10
            y_end = 60

            # Soft shadow (centered)
            shadow = tk.Frame(self.root, bg="#e0e0e0", bd=0, highlightthickness=0)
            shadow.place(x=x_center+4, y=y_start+4, width=width, height=height)
            shadow.lower()
            self.motion_toast_shadow = shadow

            # Main toast frame (rounded corners, border)
            self.motion_toast_frame = tk.Frame(
                self.root,
                bg=bg_color,
                bd=0,
                highlightthickness=2,
                highlightbackground=border_color,
                relief="ridge"
            )
            self.motion_toast_frame.place(x=x_center, y=y_start, width=width, height=height)
            self.motion_toast_frame.lift()
            self.motion_toast_frame.update()
            self.motion_toast_frame.tkraise()

            # Content
            icon_label = tk.Label(self.motion_toast_frame, text=icon, font=("Arial", 20, "bold"), bg=bg_color, fg=fg_color, bd=0)
            icon_label.pack(side="left", padx=(18, 8), pady=10)
            msg_label = tk.Label(self.motion_toast_frame, text=message, font=("Vazirmatn", 13, "bold"), bg=bg_color, fg=fg_color, wraplength=width-80, justify="right", anchor="w", bd=0)
            msg_label.pack(side="left", fill="both", expand=True, padx=(0, 18), pady=10)

            # Slide down + fade in animation
            def animate_in(step=0):
                if not self.motion_toast_frame.winfo_exists():
                    return
                total_steps = 18
                progress = step / total_steps
                y = int(y_start + (y_end - y_start) * (1 - (1 - progress) ** 2))  # Ease out
                alpha = min(1.0, 0.3 + 0.7 * progress)
                self.motion_toast_frame.place_configure(y=y)
                self.motion_toast_shadow.place_configure(y=y+4)
                try:
                    self.root.attributes('-alpha', 1.0)  # Ensure window is not transparent
                except:
                    pass
                if step < total_steps:
                    self.motion_toast_frame.update_idletasks()
                    self.root.after(12, lambda: animate_in(step+1))
            animate_in()

            # Fade out and slide down
            def animate_out(step=0):
                if not self.motion_toast_frame.winfo_exists():
                    return
                total_steps = 18
                progress = step / total_steps
                y = int(y_end + 30 * progress)
                self.motion_toast_frame.place_configure(y=y)
                self.motion_toast_shadow.place_configure(y=y+4)
                if progress < 1.0:
                    self.root.after(18, lambda: animate_out(step+1))
                else:
                    try:
                        self.motion_toast_frame.destroy()
                        self.motion_toast_shadow.destroy()
                    except:
                        pass
            self.root.after(duration, animate_out)
        except Exception as e:
            print(f"Motion Toast Error: {e}")

    def show_success_toast(self, message):
        self.show_motion_toast(message, "success")
    def show_error_toast(self, message):
        self.show_motion_toast(message, "error")
    def show_warning_toast(self, message):
        self.show_motion_toast(message, "warning")
    def show_info_toast(self, message):
        self.show_motion_toast(message, "info")

    def show_ui_adjuster(self):
        """Show UI Layout Adjuster directly in the selected menu with real-time changes"""
        try:
            # First, show the room entry form
            self.show_room_entry()
            
            # Create UI adjustment panel on top of the room entry form
            self.create_ui_adjustment_panel()
            
            self.show_success_toast("ابزار تنظیم UI فعال شد! تغییرات به صورت آنی اعمال می‌شود.")
            logging.info("UI Adjuster activated in room entry form")
            
        except Exception as e:
            error_msg = f"خطا در فعال‌سازی تنظیم کننده UI: {str(e)}"
            self.show_error(error_msg)
            logging.error(f"Failed to activate UI adjuster: {e}")
    
    def create_ui_adjustment_panel(self):
        # Only allow for ROOT user
        if getattr(self, 'current_user', None) != 'ROOT':
            return
        try:
            # Create adjustment panel
            adjustment_frame = ttk.LabelFrame(
                self.content_frame,
                text="🎨 تنظیم کننده UI - ROOT (کشیدن با موس برای تغییر اندازه)",
                padding="10"
            )
            adjustment_frame.pack(fill="x", padx=10, pady=5, before=self.content_frame.winfo_children()[0])
            
            # Create instruction frame
            instruction_frame = ttk.Frame(adjustment_frame)
            instruction_frame.pack(fill="x", pady=(0, 10))
            
            instruction_text = """
            📋 دستورالعمل:
            1. روی هر فیلد کلیک کنید تا انتخاب شود (رنگ آبی)
            2. با کشیدن گوشه‌های فیلد، اندازه آن را تغییر دهید
            3. با کشیدن فیلد، فاصله آن را تنظیم کنید
            4. روی جدول کلیک و کشیدن برای تغییر اندازه
            5. تغییرات را ذخیره کنید
            """
            
            instruction_label = ttk.Label(
                instruction_frame, 
                text=instruction_text, 
                font=("Segoe UI", 9),
                foreground="#2C3E50",
                justify="left"
            )
            instruction_label.pack(anchor="w")
            
            # Create status frame
            status_frame = ttk.LabelFrame(adjustment_frame, text="📌 وضعیت", padding="5")
            status_frame.pack(fill="x", pady=(0, 10))
            
            self.status_label = ttk.Label(
                status_frame, 
                text="هیچ فیلدی انتخاب نشده است", 
                font=("Segoe UI", 9, "bold"),
                foreground="#E74C3C"
            )
            self.status_label.pack()
            
            # Action buttons
            button_frame = ttk.Frame(adjustment_frame)
            button_frame.pack(fill="x", pady=(10, 0))
            
            ttk.Button(
                button_frame,
                text="💾 ذخیره تنظیمات",
                command=self.save_direct_ui_settings,
                style="Success.TButton"
            ).pack(side="left", padx=(0, 10))
            
            ttk.Button(
                button_frame,
                text="🔄 بازنشانی",
                command=self.reset_direct_ui_settings,
                style="Warning.TButton"
            ).pack(side="left", padx=(0, 10))
            
            ttk.Button(
                button_frame,
                text="❌ بستن تنظیمات",
                command=self.close_ui_adjustment_panel,
                style="Danger.TButton"
            ).pack(side="right")
            
            # Store reference to adjustment frame
            self.ui_adjustment_panel = adjustment_frame
            
            # Initialize direct manipulation system
            self.selected_widget = None
            self.selected_widget_type = None
            self.drag_start = None
            self.resize_mode = None
            self.original_sizes = {}
            self.field_settings = {}
            
            # Enable direct field manipulation after a short delay
            self.root.after(200, self.enable_direct_field_manipulation)
            
            logging.info("UI adjustment panel created successfully")
            
        except Exception as e:
            logging.error(f"Failed to create UI adjustment panel: {e}")
    
    def get_room_form_widgets(self):
        """Get all widgets from the room entry form for manipulation"""
        try:
            widgets = {
                'entries': {},
                'labels': [],
                'treeview': None,
                'frames': []
            }
            
            if hasattr(self, 'room_entry_form') and self.room_entry_form:
                # Get all widgets from the room entry form
                def collect_widgets(parent):
                    try:
                        for child in parent.winfo_children():
                            # Collect entries and comboboxes
                            if isinstance(child, (ttk.Entry, ttk.Combobox)):
                                widget_name = self.get_widget_name(child)
                                widgets['entries'][widget_name] = child
                                logging.info(f"Found entry: {widget_name}")
                            
                            # Collect labels
                            elif isinstance(child, ttk.Label):
                                widgets['labels'].append(child)
                                logging.info(f"Found label: {child.cget('text') if hasattr(child, 'cget') else 'Unknown'}")
                            
                            # Collect treeview
                            elif isinstance(child, ttk.Treeview):
                                widgets['treeview'] = child
                                logging.info("Found treeview")
                            
                            # Collect frames
                            elif isinstance(child, (ttk.Frame, ttk.LabelFrame)):
                                widgets['frames'].append(child)
                            
                            # Recursively collect from child widgets
                            collect_widgets(child)
                    except Exception as e:
                        logging.error(f"Error collecting widgets from {parent}: {e}")
                
                # Start collection from room entry form
                collect_widgets(self.room_entry_form)
                
                # Also try to collect from content_frame if needed
                if not widgets['treeview']:
                    collect_widgets(self.content_frame)
                
                logging.info(f"Collected widgets: {len(widgets['entries'])} entries, {len(widgets['labels'])} labels, treeview: {widgets['treeview'] is not None}")
                
            return widgets
            
        except Exception as e:
            logging.error(f"Failed to get room form widgets: {e}")
            return {'entries': {}, 'labels': [], 'treeview': None, 'frames': []}
    
    def get_widget_name(self, widget):
        """Get a unique name for the widget"""
        try:
            # Try to get text from widget
            if hasattr(widget, 'cget'):
                try:
                    text = widget.cget('text')
                    if text and len(text.strip()) > 0:
                        return text.strip()
                except:
                    pass
                
                # Try to get placeholder
                try:
                    placeholder = widget.cget('placeholder')
                    if placeholder:
                        return placeholder
                except:
                    pass
            
            # Return widget type and id
            return f"{type(widget).__name__}_{id(widget)}"
            
        except Exception as e:
            logging.error(f"Failed to get widget name: {e}")
            return f"Unknown_{id(widget)}"
    
    def enable_direct_field_manipulation(self):
        # Only allow for ROOT user
        if getattr(self, 'current_user', None) != 'ROOT':
            return
        try:
            if hasattr(self, 'room_entry_form') and self.room_entry_form:
                # Get all widgets and add direct manipulation capability
                widgets = self.get_room_form_widgets()
                
                logging.info(f"Found {len(widgets['entries'])} entries, {len(widgets['labels'])} labels, treeview: {widgets['treeview'] is not None}")
                
                # Add click and drag handlers to entries
                for entry_name, entry in widgets['entries'].items():
                    if isinstance(entry, (ttk.Entry, ttk.Combobox)):
                        # Store original properties
                        try:
                            self.original_sizes[entry] = {
                                'width': entry.cget('width') if hasattr(entry, 'cget') else 8,
                                'font': entry.cget('font') if hasattr(entry, 'cget') else ("Segoe UI", 10)
                            }
                        except:
                            self.original_sizes[entry] = {'width': 8, 'font': ("Segoe UI", 10)}
                        
                        # Add event bindings
                        entry.bind("<Button-1>", lambda e, w=entry: self.select_widget_for_manipulation(w, "Entry"))
                        entry.bind("<B1-Motion>", self.on_widget_drag)
                        entry.bind("<ButtonRelease-1>", self.on_widget_release)
                        entry.bind("<Enter>", lambda e, w=entry: self.on_widget_hover(w))
                        entry.bind("<Leave>", lambda e, w=entry: self.on_widget_leave(w))
                        
                        logging.info(f"Added bindings to entry: {entry_name}")
                
                # Add click and drag handlers to labels
                for i, label in enumerate(widgets['labels']):
                    # Store original properties
                    try:
                        self.original_sizes[label] = {
                            'font': label.cget('font') if hasattr(label, 'cget') else ("Segoe UI", 10, "bold")
                        }
                    except:
                        self.original_sizes[label] = {'font': ("Segoe UI", 10, "bold")}
                    
                    # Add event bindings
                    label.bind("<Button-1>", lambda e, w=label: self.select_widget_for_manipulation(w, "Label"))
                    label.bind("<B1-Motion>", self.on_widget_drag)
                    label.bind("<ButtonRelease-1>", self.on_widget_release)
                    label.bind("<Enter>", lambda e, w=label: self.on_widget_hover(w))
                    label.bind("<Leave>", lambda e, w=label: self.on_widget_leave(w))
                    
                    logging.info(f"Added bindings to label {i}")
                
                # Add click and drag handlers to table
                if widgets['treeview']:
                    tree = widgets['treeview']
                    # Store original properties
                    try:
                        self.original_sizes[tree] = {
                            'height': tree.cget('height') if hasattr(tree, 'cget') else 12
                        }
                    except:
                        self.original_sizes[tree] = {'height': 12}
                    
                    # Add event bindings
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
        """Select a widget for direct manipulation"""
        try:
            # Clear previous selection
            if self.selected_widget:
                self.clear_widget_selection()
            
            # Select new widget
            self.selected_widget = widget
            self.selected_widget_type = widget_type
            
            # Highlight selected widget
            if widget_type in ["Entry", "Combobox"]:
                # Use background color for entry widgets
                widget.configure(background="#E8F4FD")
            elif widget_type == "Label":
                widget.configure(background="#E8F4FD", relief="solid", borderwidth=1)
            elif widget_type == "Table":
                # For Treeview, use style or other visual indicators
                try:
                    # Try to use style if available
                    widget.configure(style="Selected.Treeview")
                except:
                    # Fallback: use relief and border
                    widget.configure(relief="solid", borderwidth=2)
            
            # Update status
            widget_name = self.get_widget_display_name(widget)
            if hasattr(self, 'status_label') and self.status_label:
                self.status_label.configure(
                    text=f"فیلد انتخاب‌شده: {widget_name} - برای تغییر اندازه کشیدن کنید",
                    foreground="#27AE60"
                )
            
            # Store drag start position
            self.drag_start = widget.winfo_pointerxy()
            
            self.show_info_toast(f"فیلد {widget_name} انتخاب شد - کشیدن برای تغییر اندازه")
            logging.info(f"Selected widget for manipulation: {widget_name} ({widget_type})")
            
        except Exception as e:
            logging.error(f"Failed to select widget for manipulation: {e}")
    
    def clear_widget_selection(self):
        """Clear current widget selection"""
        try:
            if self.selected_widget:
                # Restore original style
                if self.selected_widget_type in ["Entry", "Combobox"]:
                    self.selected_widget.configure(background="white")
                elif self.selected_widget_type == "Label":
                    self.selected_widget.configure(background="", relief="", borderwidth=0)
                elif self.selected_widget_type == "Table":
                    try:
                        # Try to restore original style
                        self.selected_widget.configure(style="TTreeview")
                    except:
                        # Fallback: remove relief and border
                        self.selected_widget.configure(relief="", borderwidth=0)
                
                self.selected_widget = None
                self.selected_widget_type = None
                self.drag_start = None
                self.resize_mode = None
                
                # Update status
                if hasattr(self, 'status_label') and self.status_label:
                    self.status_label.configure(
                        text="هیچ فیلدی انتخاب نشده است",
                        foreground="#E74C3C"
                    )
                
        except Exception as e:
            logging.error(f"Failed to clear widget selection: {e}")
    
    def on_widget_hover(self, widget):
        """Handle widget hover for visual feedback"""
        try:
            if widget != self.selected_widget:
                # Show hover effect
                if isinstance(widget, (ttk.Entry, ttk.Combobox)):
                    widget.configure(background="#F0F8FF")
                elif isinstance(widget, ttk.Label):
                    widget.configure(background="#F0F8FF")
                elif isinstance(widget, ttk.Treeview):
                    # For Treeview, use relief for hover effect
                    widget.configure(relief="solid", borderwidth=1)
        except Exception as e:
            logging.error(f"Failed to handle widget hover: {e}")
    
    def on_widget_leave(self, widget):
        """Handle widget leave for visual feedback"""
        try:
            if widget != self.selected_widget:
                # Remove hover effect
                if isinstance(widget, (ttk.Entry, ttk.Combobox)):
                    widget.configure(background="white")
                elif isinstance(widget, ttk.Label):
                    widget.configure(background="")
                elif isinstance(widget, ttk.Treeview):
                    # Remove hover effect for Treeview
                    widget.configure(relief="", borderwidth=0)
        except Exception as e:
            logging.error(f"Failed to handle widget leave: {e}")
    
    def on_widget_drag(self, event):
        """Handle widget drag for resizing and repositioning"""
        try:
            if not self.selected_widget or not self.drag_start:
                return
            
            current_pos = event.widget.winfo_pointerxy()
            delta_x = current_pos[0] - self.drag_start[0]
            delta_y = current_pos[1] - self.drag_start[1]
            
            # Determine resize mode based on drag direction and widget type
            if not self.resize_mode:
                if abs(delta_x) > abs(delta_y):
                    self.resize_mode = "width"
                else:
                    self.resize_mode = "height"
            
            # Apply changes based on resize mode
            if self.resize_mode == "width" and self.selected_widget_type in ["Entry", "Combobox"]:
                # Resize width with better sensitivity
                try:
                    current_width = self.selected_widget.cget('width') if hasattr(self.selected_widget, 'cget') else 8
                    # More responsive width change
                    width_change = delta_x // 5  # More sensitive
                    new_width = max(3, min(50, current_width + width_change))
                    self.selected_widget.configure(width=new_width)
                    
                    # Store setting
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
                # Resize table height with better sensitivity
                try:
                    current_height = self.selected_widget.cget('height') if hasattr(self.selected_widget, 'cget') else 12
                    # More responsive height change
                    height_change = delta_y // 5  # More sensitive
                    new_height = max(3, min(50, current_height + height_change))
                    self.selected_widget.configure(height=new_height)
                    
                    # Store setting
                    widget_id = id(self.selected_widget)
                    if widget_id not in self.field_settings:
                        self.field_settings[widget_id] = {}
                    self.field_settings[widget_id]['height'] = new_height
                    
                    if hasattr(self, 'status_label') and self.status_label:
                        self.status_label.configure(text=f"ارتفاع جدول: {new_height}")
                    
                    logging.info(f"Resized table height to: {new_height}")
                except Exception as e:
                    logging.error(f"Failed to resize table height: {e}")
            
            # Update drag start position for continuous dragging
            self.drag_start = current_pos
            
        except Exception as e:
            logging.error(f"Failed to handle widget drag: {e}")
    
    def on_widget_release(self, event):
        """Handle widget release"""
        try:
            if self.selected_widget:
                self.resize_mode = None
                self.drag_start = None
                
                # Show completion message
                widget_name = self.get_widget_display_name(self.selected_widget)
                self.show_success_toast(f"تغییرات فیلد {widget_name} اعمال شد")
                
        except Exception as e:
            logging.error(f"Failed to handle widget release: {e}")
    
    def get_widget_display_name(self, widget):
        """Get a readable display name for the widget"""
        try:
            if hasattr(widget, 'cget'):
                # Try to get text from widget
                try:
                    text = widget.cget('text')
                    if text and len(text.strip()) > 0:
                        return text.strip()
                except:
                    pass
                
                # Try to get placeholder
                try:
                    placeholder = widget.cget('placeholder')
                    if placeholder:
                        return placeholder
                except:
                    pass
            
            # Return widget type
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
        """Save direct manipulation settings"""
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
        """Reset direct manipulation settings to original"""
        try:
            # Restore original sizes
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
            
            # Clear field settings
            self.field_settings = {}
            
            # Clear selection
            self.clear_widget_selection()
            
            self.show_info_toast("تنظیمات به حالت اصلی بازگردانده شد!")
            logging.info("Direct UI settings reset")
            
        except Exception as e:
            self.show_error_toast(f"خطا در بازنشانی تنظیمات: {str(e)}")
            logging.error(f"Failed to reset direct UI settings: {e}")

    def close_ui_adjustment_panel(self):
        """Close the UI adjustment panel if it exists"""
        try:
            if self.ui_adjustment_panel and self.ui_adjustment_panel.winfo_exists():
                self.ui_adjustment_panel.destroy()
                self.ui_adjustment_panel = None
                logging.info("UI adjustment panel closed")
        except Exception as e:
            logging.error(f"Failed to close UI adjustment panel: {e}")

    def show_quick_ui_adjuster(self):
        """Show a simplified UI adjuster with direct controls"""
        try:
            # Create a simple floating window for UI adjustment
            adjuster_window = tk.Toplevel(self.root)
            adjuster_window.title("🎨 تنظیم سریع UI - ROOT")
            adjuster_window.geometry("400x500")
            adjuster_window.resizable(False, False)
            adjuster_window.transient(self.root)
            adjuster_window.grab_set()
            
            # Center the window
            adjuster_window.update_idletasks()
            x = (adjuster_window.winfo_screenwidth() // 2) - (400 // 2)
            y = (adjuster_window.winfo_screenheight() // 2) - (500 // 2)
            adjuster_window.geometry(f"400x500+{x}+{y}")
            
            # Main frame
            main_frame = ttk.Frame(adjuster_window, padding="20")
            main_frame.pack(fill="both", expand=True)
            
            # Title
            title_label = ttk.Label(
                main_frame,
                text="🎨 تنظیم سریع UI",
                font=("Segoe UI", 16, "bold"),
                foreground="#2C3E50"
            )
            title_label.pack(pady=(0, 20))
            
            # Instructions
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
            
            # Status frame
            status_frame = ttk.LabelFrame(main_frame, text="📌 وضعیت انتخاب", padding="10")
            status_frame.pack(fill="x", pady=(0, 20))
            
            self.quick_status_label = ttk.Label(
                status_frame,
                text="هیچ فیلدی انتخاب نشده است",
                font=("Segoe UI", 10, "bold"),
                foreground="#E74C3C"
            )
            self.quick_status_label.pack()
            
            # Controls frame
            controls_frame = ttk.LabelFrame(main_frame, text="🎛️ تنظیمات", padding="10")
            controls_frame.pack(fill="x", pady=(0, 20))
            
            # Width control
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
            
            # Height control (for table)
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
            
            # Font size control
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
            
            # Buttons frame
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
            
            # Store references
            self.quick_adjuster_window = adjuster_window
            self.selected_widget = None
            self.selected_widget_type = None
            
            # Enable widget selection
            self.enable_quick_widget_selection()
            
            self.show_success_toast("ابزار تنظیم سریع UI فعال شد!")
            logging.info("Quick UI adjuster opened")
            
        except Exception as e:
            self.show_error_toast(f"خطا در باز کردن تنظیم‌کننده: {str(e)}")
            logging.error(f"Failed to open quick UI adjuster: {e}")

    def enable_quick_widget_selection(self):
        """Enable simple widget selection for quick adjuster"""
        try:
            if hasattr(self, 'room_entry_form') and self.room_entry_form:
                widgets = self.get_room_form_widgets()
                
                # Add click handlers to entries
                for entry_name, entry in widgets['entries'].items():
                    if isinstance(entry, (ttk.Entry, ttk.Combobox)):
                        entry.bind("<Button-1>", lambda e, w=entry: self.select_widget_quick(w, "Entry"))
                
                # Add click handlers to labels
                for label in widgets['labels']:
                    label.bind("<Button-1>", lambda e, w=label: self.select_widget_quick(w, "Label"))
                
                # Add click handlers to table
                if widgets['treeview']:
                    widgets['treeview'].bind("<Button-1>", lambda e, w=widgets['treeview']: self.select_widget_quick(w, "Table"))
                
                logging.info("Quick widget selection enabled")
                
        except Exception as e:
            logging.error(f"Failed to enable quick widget selection: {e}")

    def select_widget_quick(self, widget, widget_type):
        """Select widget for quick adjustment"""
        try:
            # Clear previous selection
            if self.selected_widget:
                self.clear_quick_selection()
            
            # Select new widget
            self.selected_widget = widget
            self.selected_widget_type = widget_type
            
            # Highlight selected widget
            if widget_type in ["Entry", "Combobox"]:
                widget.configure(background="#E8F4FD")
            elif widget_type == "Label":
                widget.configure(background="#E8F4FD", relief="solid", borderwidth=1)
            elif widget_type == "Table":
                widget.configure(relief="solid", borderwidth=2)
            
            # Update status and controls
            widget_name = self.get_widget_display_name(widget)
            if hasattr(self, 'quick_status_label'):
                self.quick_status_label.configure(
                    text=f"انتخاب شده: {widget_name}",
                    foreground="#27AE60"
                )
            
            # Update slider values based on widget type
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
        """Clear current widget selection"""
        try:
            if self.selected_widget:
                # Restore original style
                if self.selected_widget_type in ["Entry", "Combobox"]:
                    self.selected_widget.configure(background="white")
                elif self.selected_widget_type == "Label":
                    self.selected_widget.configure(background="", relief="", borderwidth=0)
                elif self.selected_widget_type == "Table":
                    self.selected_widget.configure(relief="", borderwidth=0)
                
                self.selected_widget = None
                self.selected_widget_type = None
                
                # Update status
                if hasattr(self, 'quick_status_label'):
                    self.quick_status_label.configure(
                        text="هیچ فیلدی انتخاب نشده است",
                        foreground="#E74C3C"
                    )
                
                # Disable sliders
                self.width_scale.configure(state="disabled")
                self.height_scale.configure(state="disabled")
                
        except Exception as e:
            logging.error(f"Failed to clear quick selection: {e}")

    def on_width_change(self, value):
        """Handle width change for selected widget"""
        try:
            if self.selected_widget and self.selected_widget_type in ["Entry", "Combobox"]:
                new_width = int(float(value))
                self.selected_widget.configure(width=new_width)
                
                # Auto-save setting
                widget_id = id(self.selected_widget)
                if not hasattr(self, 'quick_field_settings'):
                    self.quick_field_settings = {}
                if widget_id not in self.quick_field_settings:
                    self.quick_field_settings[widget_id] = {}
                self.quick_field_settings[widget_id]['width'] = new_width
                
                # Save to file
                self.save_quick_settings()
                
        except Exception as e:
            logging.error(f"Failed to change width: {e}")

    def on_height_change(self, value):
        """Handle height change for selected widget"""
        try:
            if self.selected_widget and self.selected_widget_type == "Table":
                new_height = int(float(value))
                self.selected_widget.configure(height=new_height)
                
                # Auto-save setting
                widget_id = id(self.selected_widget)
                if not hasattr(self, 'quick_field_settings'):
                    self.quick_field_settings = {}
                if widget_id not in self.quick_field_settings:
                    self.quick_field_settings[widget_id] = {}
                self.quick_field_settings[widget_id]['height'] = new_height
                
                # Save to file
                self.save_quick_settings()
                
        except Exception as e:
            logging.error(f"Failed to change height: {e}")

    def on_font_change(self, value):
        """Handle font size change for selected widget"""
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
                
                # Auto-save setting
                widget_id = id(self.selected_widget)
                if not hasattr(self, 'quick_field_settings'):
                    self.quick_field_settings = {}
                if widget_id not in self.quick_field_settings:
                    self.quick_field_settings[widget_id] = {}
                self.quick_field_settings[widget_id]['font_size'] = new_font_size
                
                # Save to file
                self.save_quick_settings()
                
        except Exception as e:
            logging.error(f"Failed to change font size: {e}")

    def save_quick_settings(self):
        """Auto-save quick settings to file"""
        try:
            if hasattr(self, 'quick_field_settings'):
                import json
                with open("quick_ui_settings.json", "w", encoding="utf-8") as f:
                    json.dump(self.quick_field_settings, f, indent=2, ensure_ascii=False)
                logging.info("Quick UI settings auto-saved")
        except Exception as e:
            logging.error(f"Failed to save quick settings: {e}")

    def reset_all_ui_settings(self, window):
        """Reset all UI settings to default"""
        try:
            # Clear all selections
            self.clear_quick_selection()
            
            # Reset all widgets to default
            if hasattr(self, 'room_entry_form') and self.room_entry_form:
                widgets = self.get_room_form_widgets()
                
                # Reset entries
                for entry in widgets['entries'].values():
                    if isinstance(entry, (ttk.Entry, ttk.Combobox)):
                        entry.configure(width=8, font=("Segoe UI", 10))
                
                # Reset labels
                for label in widgets['labels']:
                    label.configure(font=("Segoe UI", 10, "bold"))
                
                # Reset table
                if widgets['treeview']:
                    widgets['treeview'].configure(height=12)
            
            # Clear settings
            self.quick_field_settings = {}
            self.save_quick_settings()
            
            self.show_success_toast("همه تنظیمات به حالت پیش‌فرض بازگردانده شد!")
            logging.info("All UI settings reset to default")
            
        except Exception as e:
            self.show_error_toast(f"خطا در بازنشانی تنظیمات: {str(e)}")
            logging.error(f"Failed to reset UI settings: {e}")

    def show_simple_ui_editor(self):
        """Show a simple and effective UI editor with drag & drop capabilities"""
        try:
            # Create editor window
            editor_window = tk.Toplevel(self.root)
            editor_window.title("🎨 ویرایشگر ساده UI - ROOT")
            editor_window.geometry("600x700")
            editor_window.resizable(True, True)
            editor_window.transient(self.root)
            editor_window.grab_set()
            
            # Center the window
            editor_window.update_idletasks()
            x = (editor_window.winfo_screenwidth() // 2) - (600 // 2)
            y = (editor_window.winfo_screenheight() // 2) - (700 // 2)
            editor_window.geometry(f"600x700+{x}+{y}")
            
            # Main frame
            main_frame = ttk.Frame(editor_window, padding="20")
            main_frame.pack(fill="both", expand=True)
            
            # Title
            title_label = ttk.Label(
                main_frame,
                text="🎨 ویرایشگر ساده UI",
                font=("Segoe UI", 18, "bold"),
                foreground="#2C3E50"
            )
            title_label.pack(pady=(0, 20))
            
            # Instructions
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
            
            # Selected field info
            info_frame = ttk.LabelFrame(main_frame, text="📌 اطلاعات فیلد انتخاب شده", padding="10")
            info_frame.pack(fill="x", pady=(0, 20))
            
            self.field_info_label = ttk.Label(
                info_frame,
                text="هیچ فیلدی انتخاب نشده است",
                font=("Segoe UI", 11, "bold"),
                foreground="#E74C3C"
            )
            self.field_info_label.pack()
            
            # Field name editor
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
            
            # Size controls
            size_frame = ttk.LabelFrame(main_frame, text="📏 تنظیم اندازه", padding="10")
            size_frame.pack(fill="x", pady=(0, 20))
            
            # Width control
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
            
            # Height control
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
            
            # Font size control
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
            
            # Action buttons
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
            
            # Store references
            self.simple_editor_window = editor_window
            self.selected_widget = None
            self.selected_widget_type = None
            self.original_widget_name = None
            
            # Enable field selection
            self.enable_simple_field_selection()
            
            self.show_success_toast("ویرایشگر ساده UI فعال شد!")
            logging.info("Simple UI editor opened")
            
        except Exception as e:
            self.show_error_toast(f"خطا در باز کردن ویرایشگر: {str(e)}")
            logging.error(f"Failed to open simple UI editor: {e}")

    def enable_simple_field_selection(self):
        """Enable simple field selection for the editor"""
        try:
            if hasattr(self, 'room_entry_form') and self.room_entry_form:
                widgets = self.get_room_form_widgets()
                
                # Add click handlers to entries
                for entry_name, entry in widgets['entries'].items():
                    if isinstance(entry, (ttk.Entry, ttk.Combobox)):
                        entry.bind("<Button-1>", lambda e, w=entry, n=entry_name: self.select_field_simple(w, "Entry", n))
                
                # Add click handlers to labels
                for i, label in enumerate(widgets['labels']):
                    label_text = label.cget('text') if hasattr(label, 'cget') else f"Label_{i}"
                    label.bind("<Button-1>", lambda e, w=label, n=label_text: self.select_field_simple(w, "Label", n))
                
                # Add click handlers to table
                if widgets['treeview']:
                    widgets['treeview'].bind("<Button-1>", lambda e, w=widgets['treeview']: self.select_field_simple(w, "Table", "جدول"))
                
                logging.info("Simple field selection enabled")
                
        except Exception as e:
            logging.error(f"Failed to enable simple field selection: {e}")

    def select_field_simple(self, widget, widget_type, widget_name):
        """Select field for simple editing"""
        try:
            # Clear previous selection
            if self.selected_widget:
                self.clear_simple_selection()
            
            # Select new widget
            self.selected_widget = widget
            self.selected_widget_type = widget_type
            self.original_widget_name = widget_name
            
            # Highlight selected widget
            if widget_type in ["Entry", "Combobox"]:
                widget.configure(background="#E8F4FD")
            elif widget_type == "Label":
                widget.configure(background="#E8F4FD", relief="solid", borderwidth=1)
            elif widget_type == "Table":
                widget.configure(relief="solid", borderwidth=2)
            
            # Update info and controls
            if hasattr(self, 'field_info_label'):
                self.field_info_label.configure(
                    text=f"انتخاب شده: {widget_name} ({widget_type})",
                    foreground="#27AE60"
                )
            
            # Update name field
            if hasattr(self, 'field_name_var'):
                self.field_name_var.set(widget_name)
            
            # Update slider values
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
            
            # Get current font size
            try:
                current_font = widget.cget('font') if hasattr(widget, 'cget') else ("Segoe UI", 10)
                if isinstance(current_font, str):
                    font_size = 10
                else:
                    font_size = current_font[1] if len(current_font) > 1 else 10
                self.font_var.set(font_size)
            except:
                self.font_var.set(10)
            
            self.show_info_toast(f"فیلد {widget_name} انتخاب شد")
            logging.info(f"Selected field for simple editing: {widget_name}")
            
        except Exception as e:
            logging.error(f"Failed to select field for simple editing: {e}")

    def clear_simple_selection(self):
        """Clear current field selection"""
        try:
            if self.selected_widget:
                # Restore original style
                if self.selected_widget_type in ["Entry", "Combobox"]:
                    self.selected_widget.configure(background="white")
                elif self.selected_widget_type == "Label":
                    self.selected_widget.configure(background="", relief="", borderwidth=0)
                elif self.selected_widget_type == "Table":
                    self.selected_widget.configure(relief="", borderwidth=0)
                
                self.selected_widget = None
                self.selected_widget_type = None
                self.original_widget_name = None
                
                # Update info
                if hasattr(self, 'field_info_label'):
                    self.field_info_label.configure(
                        text="هیچ فیلدی انتخاب نشده است",
                        foreground="#E74C3C"
                    )
                
                # Disable sliders
                self.width_scale.configure(state="disabled")
                self.height_scale.configure(state="disabled")
                
        except Exception as e:
            logging.error(f"Failed to clear simple selection: {e}")

    def change_field_name(self):
        """Change the name of selected field"""
        try:
            if self.selected_widget and self.selected_widget_type == "Label":
                new_name = self.field_name_var.get().strip()
                if new_name:
                    self.selected_widget.configure(text=new_name)
                    self.original_widget_name = new_name
                    
                    # Update info
                    if hasattr(self, 'field_info_label'):
                        self.field_info_label.configure(
                            text=f"انتخاب شده: {new_name} ({self.selected_widget_type})",
                            foreground="#27AE60"
                        )
                    
                    self.show_success_toast(f"نام فیلد به '{new_name}' تغییر یافت")
                    logging.info(f"Changed field name to: {new_name}")
                else:
                    self.show_warning_toast("لطفاً نام جدیدی وارد کنید")
            else:
                self.show_warning_toast("فقط برچسب‌ها قابل تغییر نام هستند")
                
        except Exception as e:
            self.show_error_toast(f"خطا در تغییر نام: {str(e)}")
            logging.error(f"Failed to change field name: {e}")

    def on_width_change_simple(self, value):
        """Handle width change for selected field"""
        try:
            if self.selected_widget and self.selected_widget_type in ["Entry", "Combobox"]:
                new_width = int(float(value))
                self.selected_widget.configure(width=new_width)
                
        except Exception as e:
            logging.error(f"Failed to change width: {e}")

    def on_height_change_simple(self, value):
        """Handle height change for selected field"""
        try:
            if self.selected_widget and self.selected_widget_type == "Table":
                new_height = int(float(value))
                self.selected_widget.configure(height=new_height)
                
        except Exception as e:
            logging.error(f"Failed to change height: {e}")

    def on_font_change_simple(self, value):
        """Handle font size change for selected field"""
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
            logging.error(f"Failed to change font size: {e}")

    def apply_changes(self):
        """Apply all changes to the selected field"""
        try:
            if self.selected_widget:
                # Changes are already applied in real-time
                self.show_success_toast("تغییرات اعمال شد!")
                logging.info("Changes applied to selected field")
            else:
                self.show_warning_toast("لطفاً ابتدا فیلدی انتخاب کنید")
                
        except Exception as e:
            self.show_error_toast(f"خطا در اعمال تغییرات: {str(e)}")
            logging.error(f"Failed to apply changes: {e}")

    def reset_changes(self):
        """Reset changes for selected field"""
        try:
            if self.selected_widget:
                # Reset to default values
                if self.selected_widget_type in ["Entry", "Combobox"]:
                    self.selected_widget.configure(width=10, font=("Segoe UI", 10))
                    self.width_var.set(10)
                elif self.selected_widget_type == "Label":
                    self.selected_widget.configure(font=("Segoe UI", 10, "bold"))
                elif self.selected_widget_type == "Table":
                    self.selected_widget.configure(height=15)
                    self.height_var.set(15)
                
                self.font_var.set(10)
                
                self.show_info_toast("تغییرات بازنشانی شد")
                logging.info("Changes reset for selected field")
            else:
                self.show_warning_toast("لطفاً ابتدا فیلدی انتخاب کنید")
                
        except Exception as e:
            self.show_error_toast(f"خطا در بازنشانی: {str(e)}")
            logging.error(f"Failed to reset changes: {e}")

    def save_simple_settings(self):
        """Save simple settings to file"""
        try:
            if hasattr(self, 'room_entry_form') and self.room_entry_form:
                widgets = self.get_room_form_widgets()
                settings = {}
                
                # Save entry settings
                for entry_name, entry in widgets['entries'].items():
                    try:
                        settings[f"entry_{entry_name}"] = {
                            'width': entry.cget('width') if hasattr(entry, 'cget') else 10,
                            'font': entry.cget('font') if hasattr(entry, 'cget') else ("Segoe UI", 10)
                        }
                    except:
                        pass
                
                # Save label settings
                for i, label in enumerate(widgets['labels']):
                    try:
                        label_text = label.cget('text') if hasattr(label, 'cget') else f"Label_{i}"
                        settings[f"label_{i}"] = {
                            'text': label_text,
                            'font': label.cget('font') if hasattr(label, 'cget') else ("Segoe UI", 10, "bold")
                        }
                    except:
                        pass
                
                # Save table settings
                if widgets['treeview']:
                    try:
                        settings['table'] = {
                            'height': widgets['treeview'].cget('height') if hasattr(widgets['treeview'], 'cget') else 15
                        }
                    except:
                        pass
                
                # Save to file
                import json
                with open("simple_ui_settings.json", "w", encoding="utf-8") as f:
                    json.dump(settings, f, indent=2, ensure_ascii=False)
                
                self.show_success_toast("تنظیمات ذخیره شد!")
                logging.info("Simple UI settings saved")
                
        except Exception as e:
            self.show_error_toast(f"خطا در ذخیره تنظیمات: {str(e)}")
            logging.error(f"Failed to save simple settings: {e}")

    def show_info_toast(self, message):
        """Show info toast notification"""
        self.show_motion_toast(message, "info")

    def show_permission_warning(self):
        self.show_warning_toast(get_text(self.language, "no_permission"))


if __name__ == "__main__":
    root = tk.Tk()
    app = DataCenterApp(root)
    root.mainloop()
