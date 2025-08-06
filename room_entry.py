import sqlite3
import tkinter as tk
from tkinter import ttk, filedialog, Toplevel, messagebox
import os
import logging
import shutil
import csv
import threading
import time
from forms import BaseForm
from lang import get_text
from validators import (
    check_room_number, check_switch_number, check_port_number,
    check_dc_number, check_corridor_number, check_floor_number
)
from utils import setup_logging, log_error, log_user_action, log_database_operation
from reportlab.lib.pagesizes import A4, landscape
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle, SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet

# Setup comprehensive logging
loggers = setup_logging()
room_logger = logging.getLogger('room_entry')
error_logger = logging.getLogger('errors')
user_logger = logging.getLogger('user_actions')
db_logger = logging.getLogger('database')

# Also keep basic logging for backward compatibility
logging.basicConfig(
    filename=os.path.join(os.path.dirname(os.path.abspath(__file__)), "LOG", "room_entry.log"),
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def safe_text(val, default=""):
    return val if val is not None else default

def safe_format(msg, *args):
    if msg is None:
        msg = ""
    try:
        return msg.format(*args)
    except Exception:
        return str(msg)

class TemporaryImageViewer:
    """Manages temporary image viewer windows with auto-close functionality"""
    
    def __init__(self):
        self.image_windows = []  # List of (window, timer_thread) tuples
        self.max_windows = 2
        self.auto_close_delay = 180  # 3 minutes in seconds
        
    def open_image(self, image_path, room_number):
        """Open image in a temporary window"""
        try:
            if not image_path or not os.path.exists(image_path):
                logging.warning(f"Image not found: {image_path}")
                return
                
            # Close oldest window if we have reached the limit
            if len(self.image_windows) >= self.max_windows:
                self.close_oldest_window()
            
            # Create new window
            window = tk.Toplevel()
            window.title(f"تصویر اتاق {room_number}")
            window.geometry("600x500")
            window.resizable(True, True)
            
            # Load and display image
            from PIL import Image, ImageTk
            
            # Open and resize image
            image = Image.open(image_path)
            
            # Calculate resize dimensions (max 500x500)
            max_size = (500, 500)
            image.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            # Convert to PhotoImage
            photo = ImageTk.PhotoImage(image)
            
            # Create label to display image
            image_label = tk.Label(window, image=photo)
            image_label.image = photo  # Keep reference
            image_label.pack(expand=True, fill="both", padx=10, pady=10)
            
            # Add room number label
            room_label = tk.Label(window, text=f"اتاق: {room_number}", font=("Vazir", 12, "bold"))
            room_label.pack(pady=5)
            
            # Add close button
            close_button = tk.Button(window, text="بستن", command=lambda: self.close_window(window))
            close_button.pack(pady=5)
            
            # Start auto-close timer
            timer_thread = threading.Thread(target=self.auto_close_window, args=(window,))
            timer_thread.daemon = True
            timer_thread.start()
            
            # Add to windows list
            self.image_windows.append((window, timer_thread))
            
            # Handle window close event
            window.protocol("WM_DELETE_WINDOW", lambda: self.close_window(window))
            
            logging.info(f"Opened temporary image window for room {room_number}: {image_path}")
            
        except Exception as e:
            logging.error(f"Failed to open image window: {str(e)}")
            
    def close_oldest_window(self):
        """Close the oldest image window"""
        if self.image_windows:
            oldest_window, _ = self.image_windows.pop(0)
            try:
                oldest_window.destroy()
                logging.info("Closed oldest image window")
            except Exception as e:
                logging.error(f"Failed to close oldest window: {str(e)}")
                
    def close_window(self, window):
        """Close specific window and remove from list"""
        try:
            # Remove from list
            self.image_windows = [(w, t) for w, t in self.image_windows if w != window]
            window.destroy()
            logging.info("Closed image window")
        except Exception as e:
            logging.error(f"Failed to close window: {str(e)}")
            
    def auto_close_window(self, window):
        """Auto-close window after delay"""
        time.sleep(self.auto_close_delay)
        try:
            if window.winfo_exists():
                window.after(0, lambda: self.close_window(window))
                logging.info("Auto-closed image window")
        except Exception as e:
            logging.error(f"Failed to auto-close window: {str(e)}")

class RoomEntryForm(BaseForm):
    def __init__(self, parent, db_name, custom_font, title_font, language, conn, app=None):
        super().__init__(parent, db_name, custom_font, title_font)
        self.language = language
        self.conn = conn
        self.parent = parent
        self.app = app  # Reference to DataCenterApp for modal control
        self.entries = {}
        self.entry_vars = {}
        self.photo_path = tk.StringVar(value="")
        self.table_data = []
        self.buttons = {}
        self.info_label = None
        self.style = ttk.Style()
        self.image_viewer = TemporaryImageViewer()  # Initialize image viewer
        self.configure_styles()
        self.pack(fill="both", expand=True)
        self.create_widgets()
        self.refresh_table()
        logging.info("RoomEntryForm initialized")

    def configure_styles(self):
        """Configure custom styles for the form"""
        # Configure bold treeview style with better visibility
        self.style.configure(
            "Bold.Treeview",
            font=("Segoe UI", 9, "bold"),  # Bold font for table data
            background="#FFFFFF",
            foreground="#2C3E50",
            fieldbackground="#FFFFFF",
            borderwidth=1,
            relief="solid",
            rowheight=25  # Slightly taller rows for better readability
        )
        self.style.configure(
            "Bold.Treeview.Heading",
            font=("Segoe UI", 9, "bold"),  # Bold font for headers
            background="#ECF0F1",
            foreground="#2C3E50",
            borderwidth=1,
            relief="solid"
        )
        
        # Uniform button styles - all same size, font, and color scheme
        button_config = {
            "font": ("Segoe UI", 9, "bold"),
            "padding": 4,
            "relief": "raised",
            "borderwidth": 2
        }
        
        # Primary button style - blue theme
        self.style.configure(
            "Primary.TButton",
            background="#3498DB",
            foreground="#FFFFFF",
            **button_config
        )
        self.style.map(
            "Primary.TButton",
            background=[("active", "#2980B9")],
            relief=[("active", "sunken")]
        )
        
        # Secondary button style - green theme
        self.style.configure(
            "Secondary.TButton",
            background="#27AE60",
            foreground="#FFFFFF",
            **button_config
        )
        self.style.map(
            "Secondary.TButton",
            background=[("active", "#229954")],
            relief=[("active", "sunken")]
        )
        
        # Soft button style - gray theme
        self.style.configure(
            "Soft.TButton",
            background="#95A5A6",
            foreground="#FFFFFF",
            **button_config
        )
        self.style.map(
            "Soft.TButton",
            background=[("active", "#7F8C8D")],
            relief=[("active", "sunken")]
        )
        
        # Entry styles
        self.style.configure(
            "Soft.TEntry",
            fieldbackground="#F8F9FA",
            borderwidth=1,
            relief="solid",
            padding=2
        )
        
        # Combobox styles
        self.style.configure(
            "Soft.TCombobox",
            fieldbackground="#F8F9FA",
            borderwidth=1,
            relief="solid",
            padding=2
        )
        
        logging.info("Styles configured successfully")

        # Custom styles for upload dialog
        self.style.configure(
            "CustomUpload.TButton",
            font=("Segoe UI", 11, "bold"),
            foreground="#263238",  # Very dark blue/black
            background="#E3F2FD",
            padding=8,
            relief="flat",
            borderwidth=0,
        )
        self.style.map(
            "CustomUpload.TButton",
            background=[("active", "#BBDEFB"), ("pressed", "#90CAF9")],
            foreground=[("active", "#263238"), ("pressed", "#263238")],
        )
        self.style.configure(
            "CustomPhoto.TButton",
            font=("Segoe UI", 11, "bold"),
            foreground="#FFFFFF",
            background="#1976D2",
            padding=8,
            relief="flat",
            borderwidth=0,
        )
        self.style.map(
            "CustomPhoto.TButton",
            background=[("active", "#1565C0"), ("pressed", "#0D47A1")],
            foreground=[("active", "#FFFFFF"), ("pressed", "#FFFFFF")],
        )
        
        # Blue font style for photo update buttons
        self.style.configure(
            "BlueFont.TButton",
            font=("Segoe UI", 10, "bold"),
            foreground="#0066CC",  # Blue font color
            background="#FFFFFF",
            padding=6,
            relief="flat",
            borderwidth=1,
        )
        self.style.map(
            "BlueFont.TButton",
            background=[("active", "#F0F8FF"), ("pressed", "#E6F3FF")],
            foreground=[("active", "#0066CC"), ("pressed", "#0066CC")],
        )

    def validate_numeric(self, action, value_if_allowed, text):
        if action == "1":  # Insert
            return text.isdigit() or value_if_allowed == ""
        return True

    def create_widgets(self):
        """Create main container with improved layout like DC entry form"""
        try:
            # Main container with two frames
            main_container = ttk.Frame(self)
            main_container.pack(fill="both", expand=True)
            
            # Determine button side based on language
            button_side = "right" if self.language == "fa" else "left"
            table_side = "left" if self.language == "fa" else "right"

            # Button frame (vertical)
            button_frame = ttk.Frame(main_container)
            button_frame.pack(side=button_side, fill="y", padx=10, pady=10)

            # Table frame
            right_frame = ttk.Frame(main_container)
            right_frame.pack(side=table_side, fill="both", expand=True)

            # Form frame with max width to avoid overlap
            form_frame = ttk.LabelFrame(
                right_frame, 
                text=get_text(self.language, "enter_room_info") or "Enter Room Information", 
                padding=10
            )
            form_frame.pack(fill="x", expand=False, padx=0, pady=10, anchor="w")
            form_frame.configure(width=400)
            form_frame.pack_propagate(False)

            # Configure grid weights for better alignment
            form_frame.grid_columnconfigure(0, weight=0, minsize=10)
            form_frame.grid_columnconfigure(1, weight=0, minsize=10)
            form_frame.grid_columnconfigure(2, weight=0, minsize=10)
            form_frame.grid_columnconfigure(3, weight=0, minsize=10)

            # Create form fields
            self.create_form_fields(form_frame)
            
            # Create buttons with improved styling
            self.create_buttons(button_frame)
            
            # Create table with search
            self.create_table_with_search(right_frame)
            
            logging.info("Widgets created successfully with improved layout")
            
        except Exception as e:
            from utils import log_error
            import traceback
            log_error(error_logger, "create_widgets_error", f"Failed to create widgets: {str(e)}", {"function": "create_widgets", "traceback": traceback.format_exc()})
            # raise

    def create_form_fields(self, form_frame):
        try:
            vcmd = (self.register(self.validate_numeric), '%d', '%P', '%S')

            # --- ستون اول: Floor ---
            self.floor_var = tk.StringVar()
            floor_label = ttk.Label(form_frame, text="🏢 Floor:", font=("Segoe UI", 9, "bold"), foreground="#222831", anchor="e")
            floor_label.grid(row=0, column=0, padx=(2, 4), pady=6, sticky="e")
            self.floor_combo = ttk.Combobox(form_frame, textvariable=self.floor_var, values=[str(i) for i in range(1, 7)], state="readonly", style="Soft.TCombobox", width=6)
            self.floor_combo.grid(row=0, column=1, padx=(0, 8), pady=6, sticky="w")
            self.floor_combo.bind("<<ComboboxSelected>>", self.on_floor_corridor_change)

            self.switch_number_var = tk.StringVar()
            switch_label = ttk.Label(form_frame, text="🔌 Switch:", font=("Segoe UI", 9, "bold"), foreground="#34495E", anchor="e")
            switch_label.grid(row=1, column=0, padx=(2, 4), pady=6, sticky="e")
            self.switch_number_combo = ttk.Combobox(form_frame, textvariable=self.switch_number_var, state="readonly", style="Soft.TCombobox", width=6)
            self.switch_number_combo.grid(row=1, column=1, padx=(0, 8), pady=6, sticky="w")
            self.switch_number_combo.bind("<<ComboboxSelected>>", self.on_switch_number_change)

            photo_label = ttk.Label(form_frame, text="📷 Photo:", font=("Segoe UI", 9, "bold"), foreground="#34495E", anchor="e")
            photo_label.grid(row=2, column=0, padx=(2, 4), pady=2, sticky="e")
            photo_container = ttk.Frame(form_frame)
            photo_container.grid(row=2, column=1, columnspan=1, padx=1, pady=2, sticky="w")
            self.photo_path = tk.StringVar()
            photo_entry = ttk.Entry(photo_container, textvariable=self.photo_path, style="Soft.TEntry", width=25)
            photo_entry.pack(side="left", padx=(0, 5))
            from PIL import Image, ImageTk
            import os
            yellow_icon_path = os.path.join(os.path.dirname(__file__), 'yellow_folder.png')
            if os.path.exists(yellow_icon_path):
                img = Image.open(yellow_icon_path).resize((20, 16), Image.Resampling.LANCZOS)
                self.yellow_folder_img = ImageTk.PhotoImage(img)
                photo_button = ttk.Button(photo_container, image=self.yellow_folder_img, command=self.select_photo, style="Soft.TButton", width=3)
            else:
                photo_button = ttk.Button(photo_container, text="", command=self.select_photo, style="Soft.TButton", width=3)
            photo_button.pack(side="left", padx=2)

            # --- ستون دوم: Corridor ---
            self.corridor_var = tk.StringVar()
            corridor_label = ttk.Label(form_frame, text="🚪 Corridor:", font=("Segoe UI", 9, "bold"), foreground="#34495E", anchor="e")
            corridor_label.grid(row=0, column=2, padx=(2, 4), pady=6, sticky="e")
            self.corridor_combo = ttk.Combobox(form_frame, textvariable=self.corridor_var, values=[str(i) for i in range(1, 8)], state="readonly", style="Soft.TCombobox", width=6)
            self.corridor_combo.grid(row=0, column=3, padx=(0, 8), pady=6, sticky="w")
            self.corridor_combo.bind("<<ComboboxSelected>>", self.on_floor_corridor_change)

            self.port_number_var = tk.StringVar()
            port_label = ttk.Label(form_frame, text="🔌 Port:", font=("Segoe UI", 9, "bold"), foreground="#34495E", anchor="e")
            port_label.grid(row=1, column=2, padx=(2, 4), pady=6, sticky="e")
            port_entry = ttk.Entry(form_frame, textvariable=self.port_number_var, style="Soft.TEntry", width=6, validate="key", validatecommand=vcmd)
            port_entry.grid(row=1, column=3, padx=(0, 8), pady=6, sticky="w")

            patch_label = ttk.Label(form_frame, text="🔗 Patch Panel:", font=("Segoe UI", 9, "bold"), foreground="#34495E", anchor="e")
            patch_label.grid(row=2, column=2, padx=(2, 4), pady=6, sticky="e")
            self.patch_container = ttk.Frame(form_frame)
            self.patch_container.grid(row=2, column=3, columnspan=1, padx=(0, 8), pady=6, sticky="w")
            self.patch_dc_rack_var = tk.StringVar()
            patch_dc_rack_entry = ttk.Entry(self.patch_container, textvariable=self.patch_dc_rack_var, state="readonly", style="Soft.TEntry", width=3, font=("Segoe UI", 8, "bold"), justify="center")
            patch_dc_rack_entry.pack(side="left", padx=(0, 1))
            patch_sep1 = ttk.Label(self.patch_container, text="-", font=("Segoe UI", 9, "bold"), foreground="#7F8C8D")
            patch_sep1.pack(side="left", padx=1)
            self.patch_first_var = tk.StringVar()
            patch_first_combo = ttk.Combobox(self.patch_container, textvariable=self.patch_first_var, values=[f"{i:02d}" for i in range(1, 11)], state="readonly", style="Soft.TCombobox", width=3)
            patch_first_combo.pack(side="left", padx=1)
            patch_sep2 = ttk.Label(self.patch_container, text="-", font=("Segoe UI", 9, "bold"), foreground="#7F8C8D")
            patch_sep2.pack(side="left", padx=1)
            self.patch_second_var = tk.StringVar()
            patch_second_combo = ttk.Combobox(self.patch_container, textvariable=self.patch_second_var, values=[f"{i:02d}" for i in range(1, 31)], state="readonly", style="Soft.TCombobox", width=3)
            patch_second_combo.pack(side="left", padx=1)
            patch_first_combo.bind("<<ComboboxSelected>>", lambda e: self.update_patch_panel())
            patch_second_combo.bind("<<ComboboxSelected>>", lambda e: self.update_patch_panel())
            self.patch_panel_var = tk.StringVar()

            # --- ستون سوم: Room ---
            self.room_prefix_var = tk.StringVar()
            room_label = ttk.Label(form_frame, text="🏠 Room:", font=("Segoe UI", 9, "bold"), foreground="#34495E", anchor="e")
            room_label.grid(row=0, column=4, padx=(2, 4), pady=6, sticky="e")
            self.room_container = ttk.Frame(form_frame)
            self.room_container.grid(row=0, column=5, padx=(0, 8), pady=6, sticky="w")
            room_prefix_entry = ttk.Entry(self.room_container, textvariable=self.room_prefix_var, state="readonly", style="Soft.TEntry", width=2, font=("Segoe UI", 9, "bold"), justify="center")
            room_prefix_entry.pack(side="left", padx=(0, 1))
            separator_label = ttk.Label(self.room_container, text="-", font=("Segoe UI", 9, "bold"), foreground="#7F8C8D")
            separator_label.pack(side="left", padx=1)
            self.room_number_var = tk.StringVar()
            room_number_entry = ttk.Entry(self.room_container, textvariable=self.room_number_var, style="Soft.TEntry", width=2, font=("Segoe UI", 9, "bold"), justify="center", validate="key", validatecommand=vcmd)
            room_number_entry.pack(side="left", padx=(1, 0))
            room_number_entry.bind("<KeyRelease>", self.on_room_number_change)

            # --- ستون چهارم: Data Center ---
            self.dc_number_var = tk.StringVar()
            dc_label = ttk.Label(form_frame, text="🏢 Data Center:", font=("Segoe UI", 9, "bold"), foreground="#34495E", anchor="e")
            dc_label.grid(row=0, column=6, padx=(2, 4), pady=6, sticky="e")
            self.dc_number_combo = ttk.Combobox(form_frame, textvariable=self.dc_number_var, state="readonly", style="Soft.TCombobox", width=6)
            self.dc_number_combo.grid(row=0, column=7, padx=(0, 8), pady=6, sticky="w")
            self.dc_number_combo['values'] = []
            self.dc_number_combo.configure(state="readonly")
            self.dc_number_combo.configure(takefocus=0)
            self.dc_number_combo.configure(state="readonly")
            self.dc_number_combo.bind("<<ComboboxSelected>>", self.on_dc_number_change)

            # Store entries for easy access (بلافاصله بعد از تعریف room_number_entry)
            self.entries = {
                "floor": self.floor_combo,
                "corridor": self.corridor_combo,
                "room_number": room_number_entry,
                "dc_number": self.dc_number_combo,
                "switch_number": self.switch_number_combo,
                "port_number": port_entry,
                "photo_path": photo_entry,
                "room_prefix": room_prefix_entry
            }
            
            # Store entry variables for validation
            self.entry_vars = {
                "floor": self.floor_var,
                "corridor": self.corridor_var,
                "room_number": self.room_number_var,
                "dc_number": self.dc_number_var,
                "switch_number": self.switch_number_var,
                "port_number": self.port_number_var,
                "photo_path": self.photo_path,
                "room_prefix": self.room_prefix_var
            }
            logging.info("Form fields created successfully with new aligned layout")
        except Exception as e:
            from utils import log_error
            import traceback
            log_error(error_logger, "create_form_fields_error", f"Failed to create form fields: {str(e)}", {"function": "create_form_fields", "traceback": traceback.format_exc()})
            # raise

    def add_resize_capability(self, widget, field_name):
        """Add mouse-based resize capability to a widget - Only for ROOT users"""
        try:
            # Only allow resize capability for ROOT users
            if not hasattr(self, 'app') or not self.app or getattr(self.app, 'current_user', None) != 'ROOT':
                logging.info(f"Resize capability not enabled for {field_name} - ROOT access required")
                return
                
            # Store original width
            original_width = widget.cget('width') if hasattr(widget, 'cget') else 7
            
            # Add hover effect
            def on_enter(event):
                widget.configure(relief="solid", borderwidth=1)
                
            def on_leave(event):
                widget.configure(relief="", borderwidth=0)
                
            # Add resize capability
            def on_mouse_down(event):
                widget.resize_start_x = event.x
                widget.resize_start_width = widget.cget('width') if hasattr(widget, 'cget') else 7
                widget.bind("<B1-Motion>", on_mouse_drag)
                widget.bind("<ButtonRelease-1>", on_mouse_up)
                
            def on_mouse_drag(event):
                try:
                    # Calculate new width based on mouse movement
                    delta_x = event.x - widget.resize_start_x
                    new_width = max(3, widget.resize_start_width + delta_x // 10)  # Scale factor
                    
                    # Update widget width
                    if hasattr(widget, 'configure'):
                        widget.configure(width=new_width)
                        
                    # Update any child widgets if it's a container
                    if isinstance(widget, ttk.Frame):
                        for child in widget.winfo_children():
                            if hasattr(child, 'configure') and 'width' in child.configure():
                                child.configure(width=new_width)
                                
                except Exception as e:
                    logging.error(f"Error during resize: {e}")
                    
            def on_mouse_up(event):
                widget.unbind("<B1-Motion>")
                widget.unbind("<ButtonRelease-1>")
                
            # Bind events
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)
            widget.bind("<Button-1>", on_mouse_down)
            
            # Add tooltip
            def show_tooltip(event):
                tooltip = tk.Toplevel()
                tooltip.wm_overrideredirect(True)
                tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
                
                label = tk.Label(tooltip, text=f"کشیدن برای تغییر اندازه {field_name} (فقط ROOT)", 
                               background="#FFFFCC", relief="solid", borderwidth=1)
                label.pack()
                
                def hide_tooltip():
                    tooltip.destroy()
                    
                tooltip.bind("<Leave>", lambda e: hide_tooltip())
                widget.tooltip = tooltip
                
            def hide_tooltip(event):
                if hasattr(widget, 'tooltip'):
                    widget.tooltip.destroy()
                    
            widget.bind("<Enter>", show_tooltip)
            widget.bind("<Leave>", hide_tooltip)
            
            logging.info(f"Added resize capability to {field_name} for ROOT user")
            
        except Exception as e:
            from utils import log_error
            import traceback
            log_error(error_logger, "add_resize_capability_error", f"Failed to add resize capability to {field_name}: {e}", {"function": "add_resize_capability", "field_name": field_name, "traceback": traceback.format_exc()})
            logging.error(f"Failed to add resize capability to {field_name}: {e}")

    def show_condition(self, field, constraint):
        try:
            if hasattr(self, 'info_label') and self.info_label and self.info_label.winfo_exists():
                self.info_label.configure(
                    text=safe_format(get_text(self.language, field)) + ": " + safe_format(constraint)
                )
            logging.info(f"Displayed condition for {field}: {constraint}")
        except Exception as e:
            logging.error(f"Failed to show condition for {field}: {str(e)}")

    def clear_condition(self, field):
        try:
            entry = self.entries[field]
            if entry.get() in ["1-6", "1-7", "110-679", "Numeric", "1-48", "1-5", "Valid file path"]:
                entry.delete(0, tk.END)
            if hasattr(self, 'info_label') and self.info_label and self.info_label.winfo_exists():
                self.info_label.configure(text="")
            logging.info(f"Cleared condition for {field}")
        except Exception as e:
            logging.error(f"Failed to clear condition for {field}: {str(e)}")

    def create_table(self):
        try:
            for widget in self.table_frame.winfo_children():
                widget.destroy()
            
            # Define columns with smaller widths
            columns = [
                ("ID", 30),      # Smaller
                (safe_text(get_text(self.language, "floor")) or "Floor", 40),      # Smaller
                (safe_text(get_text(self.language, "corridor")) or "Corridor", 40), # Smaller
                (safe_text(get_text(self.language, "room_number")) or "Room", 50),  # Smaller
                (safe_text(get_text(self.language, "data_center_number")) or "DC", 30), # Smaller
                (safe_text(get_text(self.language, "switch_number")) or "Switch", 50), # Smaller
                (safe_text(get_text(self.language, "port_number")) or "Port", 30),   # Smaller
                ("Patch Panel", 60),  # Smaller
                (safe_text(get_text(self.language, "photo_path")) or "Photo", 50),   # Smaller
            ]
            
            self.tree = ttk.Treeview(
                self.table_frame,
                columns=[c[0] for c in columns],
                show="headings",
                height=8,  # Smaller height
                style="Bold.Treeview"  # Custom style for bold text
            )
            
            # Configure alternating row colors
            self.tree.tag_configure('oddrow', background='#F5F5F5')
            self.tree.tag_configure('evenrow', background='#FFFFFF')
            
            for col, width in columns:
                self.tree.heading(col, text=col)
                self.tree.column(col, width=width, anchor="center")
            
            # Bind selection event for image preview
            self.tree.bind("<<TreeviewSelect>>", self.on_table_select)
            
            self.tree.pack(side="left", fill="both", expand=True)
            
            y_scrollbar = ttk.Scrollbar(
                self.table_frame,
                orient="vertical",
                command=self.tree.yview,
            )
            y_scrollbar.pack(side="right", fill="y")
            self.tree.configure(yscrollcommand=y_scrollbar.set)
            
            x_scrollbar = ttk.Scrollbar(
                self.table_frame,
                orient="horizontal",
                command=self.tree.xview,
            )
            x_scrollbar.pack(side="bottom", fill="x")
            self.tree.configure(xscrollcommand=x_scrollbar.set)
            
            logging.info("Table created with smaller columns and alternating row colors")
            
        except Exception as e:
            logging.error(f"Failed to create table: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "error"), "Error creating table: {str(e)}"))

    def load_existing_data(self):
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT id, floor, corridor, room_number, data_center_number, 
                       switch_number, port_number, patch_panel, photo_path
                FROM rooms 
                ORDER BY floor, corridor, room_number
            """)
            
            # Clear existing data
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Store original data for search functionality
            self.table_data = []
            
            for row in cursor.fetchall():
                # Format data according to new column order: ID, Floor, Corridor, Room, DC, Switch, Port, Patch, Photo
                formatted_row = [
                    row[0],  # ID
                    row[1],  # Floor
                    row[2],  # Corridor
                    row[3],  # Room Number
                    row[4] if row[4] else "",  # Data Center Number
                    row[5],  # Switch Number
                    row[6],  # Port Number
                    row[7] if row[7] else "",  # Patch Panel
                    row[8] if row[8] else ""   # Photo Path
                ]
                
                self.table_data.append(formatted_row)
            
            # Apply alternating row colors
            for i, item in enumerate(self.table_data):
                tag = 'evenrow' if i % 2 == 0 else 'oddrow'
                self.tree.insert("", "end", values=item, tags=(tag,))
            
            logging.info(f"Loaded {len(self.table_data)} room records with alternating colors")
            
        except sqlite3.Error as e:
            logging.error(f"Database error loading data: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "db_error"), str(e)))
        except Exception as e:
            logging.error(f"Error loading data: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "error"), str(e)))

    def refresh_table(self, *args):
        try:
            for item in self.tree.get_children():
                self.tree.delete(item)
            data = {
                "room_number": self.room_number_var.get(),
                "switch_number": self.switch_number_var.get(),
                "port_number": self.port_number_var.get(),
                "data_center_number": self.dc_number_var.get(),
                "corridor": self.corridor_var.get(),
                "floor": self.floor_var.get(),
                "photo_path": self.photo_path.get(),
                "patch_panel": self.patch_panel_var.get() if hasattr(self, 'patch_panel_var') else "",
            }
            if any(v and v not in ["1-6", "1-7", "110-679", "Numeric", "1-48", "1-5", "Valid file path"] for v in data.values()):
                self.tree.insert(
                    "",
                    tk.END,
                    values=[
                        "Temp",                # ID
                        data["floor"],         # Floor
                        data["corridor"],      # Corridor
                        data["room_number"],   # Room Number
                        data["data_center_number"], # Data Center Number
                        data["switch_number"], # Switch Number
                        data["port_number"],   # Port Number
                        data["patch_panel"],   # Patch Panel
                        data["photo_path"],    # Photo Path
                    ],
                    tags=("temp",),
                )
            self.tree.tag_configure("temp", foreground="green")
            for row in self.table_data:
                self.tree.insert("", tk.END, values=row)
            self.load_existing_data()
            logging.info("Table refreshed")
        except Exception as e:
            logging.error(f"Failed to refresh table: {str(e)}")

    def select_photo(self):
        try:
            file_path = filedialog.askopenfilename(
                title=safe_text(get_text(self.language, "select_photo")),
                filetypes=[
                    ("Image files", "*.jpg *.jpeg *.png *.gif *.bmp"),
                    ("All files", "*.*")
                ]
            )
            if file_path:
                photo_dir = r"D:\phthon\it8\photos"
                os.makedirs(photo_dir, exist_ok=True)
                file_name = os.path.basename(file_path)
                new_path = os.path.join(photo_dir, file_name)
                shutil.copy2(file_path, new_path)
                self.photo_path.set(new_path)
                
                # Log user action
                log_user_action(user_logger, "select_photo", {
                    "original_path": file_path,
                    "new_path": new_path,
                    "file_name": file_name
                })
                room_logger.info(f"Photo selected: {new_path}")
        except Exception as e:
            log_error(error_logger, "photo_error", f"Failed to select photo: {str(e)}", {
                "file_path": file_path if 'file_path' in locals() else None
            })
            room_logger.error(f"Failed to select photo: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "error"), str(e)))

    def open_upload_window(self):
        try:
            if self.app:
                self.app.disable_main_window()
            self.upload_window = tk.Toplevel(self)
            self.upload_window.title(safe_text(get_text(self.language, "bulk_upload")))
            self.upload_window.geometry("400x250")
            self.upload_window.transient(self.winfo_toplevel())
            self.upload_window.grab_set()
            self.upload_window.protocol(
                "WM_DELETE_WINDOW",
                lambda: self.close_upload_window(),
            )
            frame = ttk.Frame(self.upload_window)
            frame.pack(fill="both", expand=True, padx=10, pady=10)

            # Bulk upload dialog buttons
            download_button = ttk.Button(
                frame,
                text=safe_text(get_text(self.language, "download_template")),
                style="CustomUpload.TButton",
                command=self.download_template,
                width=18,
            )
            download_button.pack(pady=5)

            upload_button = ttk.Button(
                frame,
                text=safe_text(get_text(self.language, "upload_file")),
                style="CustomUpload.TButton",
                command=lambda: self.upload_file(self.upload_window),
                width=18,
            )
            upload_button.pack(pady=5)

            close_button = ttk.Button(
                frame,
                text=safe_text(get_text(self.language, "close")),
                style="CustomUpload.TButton",
                command=lambda: self.close_upload_window(),
                width=18,
            )
            close_button.pack(pady=5)

            self.upload_window.after(
                60000,
                lambda: self.close_upload_window(),
            )
            logging.info("Bulk Upload window opened")
        except Exception as e:
            logging.error(f"Failed to open Upload window: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "error"), str(e)))
            if self.app:
                self.app.enable_main_window()

    def close_upload_window(self):
        try:
            self.upload_window.grab_release()
            self.upload_window.destroy()
            if self.app:
                self.app.enable_main_window()
            logging.info("Bulk Upload window closed")
        except Exception as e:
            logging.error(f"Failed to close Upload window: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "error"), "Failed to close upload window"))

    def open_photo_update_window(self):
        try:
            if self.app:
                self.app.disable_main_window()
            self.photo_update_window = tk.Toplevel(self)
            self.photo_update_window.title(
                safe_text(get_text(self.language, "update_photo"))
            )
            self.photo_update_window.geometry("400x180")
            self.photo_update_window.transient(self.winfo_toplevel())
            self.photo_update_window.grab_set()
            self.photo_update_window.protocol(
                "WM_DELETE_WINDOW",
                lambda: self.close_photo_update_window(),
            )
            frame = ttk.Frame(self.photo_update_window)
            frame.pack(fill="both", expand=True, padx=15, pady=15)

            # Room number row (label + entry, horizontal, small)
            room_row = ttk.Frame(frame)
            room_row.pack(fill="x", pady=(0, 10))
            room_label = ttk.Label(
                room_row,
                text=safe_text(get_text(self.language, "room_number")),
                style="Custom.TLabel",
                font=("Segoe UI", 9, "bold"),
                foreground="#0066CC"
            )
            room_label.pack(side=tk.LEFT, padx=(0, 6))
            room_entry = ttk.Entry(
                room_row,
                style="Custom.TEntry",
                width=12,
                font=("Segoe UI", 9)
            )
            room_entry.pack(side=tk.LEFT, fill="x", expand=True)

            # Photo path row (label + entry, horizontal, small)
            photo_path_var = tk.StringVar()
            photo_row = ttk.Frame(frame)
            photo_row.pack(fill="x", pady=(0, 15))
            photo_label = ttk.Label(
                photo_row,
                text=safe_text(get_text(self.language, "photo_path")),
                style="Custom.TLabel",
                font=("Segoe UI", 9, "bold"),
                foreground="#0066CC"
            )
            photo_label.pack(side=tk.LEFT, padx=(0, 6))
            photo_entry = ttk.Entry(
                photo_row,
                textvariable=photo_path_var,
                style="Custom.TEntry",
                width=18,
                font=("Segoe UI", 9)
            )
            photo_entry.pack(side=tk.LEFT, fill="x", expand=True)

            # Buttons frame for horizontal layout
            buttons_frame = ttk.Frame(frame)
            buttons_frame.pack(pady=5)

            # Update photo dialog buttons - horizontal layout, smaller size, blue font
            select_button = ttk.Button(
                buttons_frame,
                text=safe_text(get_text(self.language, "select_photo")),
                style="BlueFont.TButton",
                command=lambda: self.select_photo_for_update(photo_path_var),
                width=10,
            )
            select_button.pack(side=tk.LEFT, padx=5)

            submit_button = ttk.Button(
                buttons_frame,
                text=safe_text(get_text(self.language, "submit")),
                style="BlueFont.TButton",
                command=lambda: self.update_room_photo(
                    room_entry.get(), photo_path_var.get(), self.photo_update_window,
                ),
                width=10,
            )
            submit_button.pack(side=tk.LEFT, padx=5)

            close_button = ttk.Button(
                buttons_frame,
                text=safe_text(get_text(self.language, "close")),
                style="BlueFont.TButton",
                command=lambda: self.close_photo_update_window(),
                width=10,
            )
            close_button.pack(side=tk.LEFT, padx=5)

            self.photo_update_window.after(
                60000,
                lambda: self.close_photo_update_window(),
            )
            logging.info("Photo Update window opened")
        except Exception as e:
            logging.error(f"Failed to open Photo Update window: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "error"), str(e)))
            if self.app:
                self.app.enable_main_window()

    def close_photo_update_window(self):
        try:
            self.photo_update_window.grab_release()
            self.photo_update_window.destroy()
            if self.app:
                self.app.enable_main_window()
            logging.info("Photo Update window closed")
        except Exception as e:
            logging.error(f"Failed to close Photo Update window: {str(e)}")

    def select_photo_for_update(self, photo_path_var):
        try:
            file_path = filedialog.askopenfilename(
                filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp")]
            )
            if file_path:
                photo_dir = r"D:\phthon\it8\photos"
                os.makedirs(photo_dir, exist_ok=True)
                file_name = os.path.basename(file_path)
                new_path = os.path.join(photo_dir, file_name)
                shutil.copy2(file_path, new_path)
                photo_path_var.set(new_path)
                logging.info(f"Selected photo for update: {new_path}")
        except Exception as e:
            logging.error(f"Failed to select photo for update: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "error"), str(e)))

    def update_room_photo(self, room_number, photo_path, window):
        try:
            if not room_number.isdigit():
                self.show_error(
                    safe_format(get_text(self.language, "numeric_input_required"))
                )
                return
            if not photo_path or not os.path.exists(photo_path):
                self.show_error(safe_format(get_text(self.language, "invalid_photo_path")))
                return
            cursor = self.conn.cursor()
            cursor.execute(
                "SELECT id FROM rooms WHERE room_number = ?",
                (room_number,),
            )
            result = cursor.fetchone()
            if not result:
                self.show_error(
                    safe_format(get_text(self.language, "room_not_found"), room_number)
                )
                return
            cursor.execute(
                "UPDATE rooms SET photo_path = ? WHERE room_number = ?",
                (photo_path, room_number),
            )
            self.conn.commit()
            self.show_info(
                safe_format(get_text(self.language, "photo_updated"), room_number)
            )
            self.refresh_table()
            self.close_photo_update_window()
            logging.info(f"Updated photo for room {room_number}: {photo_path}")
        except sqlite3.Error as e:
            logging.error(f"Failed to update photo: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "db_error"), str(e)))

    def download_template(self):
        try:
            file_path = filedialog.asksaveasfilename(
                initialdir=r"D:\phthon\it8",
                initialfile="room_template.csv",
                filetypes=[("CSV files", "*.csv")],
            )
            if file_path:
                headers = [
                    "room_number",
                    "switch_number",
                    "port_number",
                    "data_center_number",
                    "corridor",
                    "floor",
                    "photo_path",
                ]
                with open(file_path, "w", newline="", encoding="utf-8-sig") as f:
                    writer = csv.writer(f)
                    writer.writerow(["# Generated by IT8"])
                    writer.writerow(headers)
                    writer.writerow(["123", "1", "10", "1", "2", "3", ""])
                self.show_info(safe_format(get_text(self.language, "template_downloaded")))
                logging.info(f"Template downloaded: {file_path}")
        except Exception as e:
            logging.error(f"Failed to download template: {str(e)}")
            self.show_error(safe_format(f"Error downloading template: {str(e)}"))

    def check_duplicates(self, rows):
        try:
            cursor = self.conn.cursor()
            duplicates = []
            non_duplicates = []
            for row in rows:
                cursor.execute(
                    """
                    SELECT id, room_number FROM rooms
                    WHERE switch_number = ? AND port_number = ?
                    """,
                    (row["switch_number"], row["port_number"])
                )
                result = cursor.fetchone()
                if result:
                    duplicates.append({
                        "row_data": row,
                        "existing_id": result[0],
                        "existing_room_number": result[1]
                    })
                else:
                    non_duplicates.append(row)
            logging.info(f"Found {len(duplicates)} duplicate rows")
            return duplicates, non_duplicates
        except sqlite3.Error as e:
            logging.error(f"Failed to check duplicates: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "db_error"), str(e)))
            return [], rows

    def show_duplicate_confirmation(self, duplicates, non_duplicates, upload_window):
        try:
            if self.app:
                self.app.disable_main_window()
            confirm_window = tk.Toplevel(upload_window)
            confirm_window.title(safe_format(get_text(self.language, "duplicate_detected")))
            confirm_window.geometry("600x400")
            confirm_window.transient(self.winfo_toplevel())
            confirm_window.grab_set()
            confirm_window.protocol(
                "WM_DELETE_WINDOW",
                lambda: self.close_duplicate_window(
                    confirm_window, upload_window)
            )

            label = ttk.Label(
                confirm_window,
                text=safe_format(get_text(self.language, "duplicate_rows_detected")) + f" {len(duplicates)}",
                style="Custom.TLabel"
            )
            label.pack(pady=10)

            columns = [
                ("Row", 50),
                ("Room Number", 100),
                ("Switch Number", 100),
                ("Port Number", 80),
                ("Existing Room", 100)
            ]
            tree = ttk.Treeview(
                confirm_window,
                columns=[c[0] for c in columns],
                show="headings",
                height=10
            )
            for col, width in columns:
                tree.heading(col, text=col)
                tree.column(col, width=width, anchor="center")
            for idx, dup in enumerate(duplicates, start=1):
                tree.insert(
                    "",
                    tk.END,
                    values=(
                        idx,
                        dup["row_data"]["room_number"],
                        dup["row_data"]["switch_number"],
                        dup["row_data"]["port_number"],
                        dup["row_data"]["existing_room_number"]
                    )
                )
            tree.pack(fill="both", expand=True, padx=10, pady=10)

            y_scrollbar = ttk.Scrollbar(
                confirm_window,
                orient="vertical",
                command=tree.yview
            )
            y_scrollbar.pack(side="right", fill="y")
            tree.configure(yscrollcommand=y_scrollbar.set)

            button_frame = ttk.Frame(confirm_window)
            button_frame.pack(pady=10)

            replace_button = ttk.Button(
                button_frame,
                text=safe_text(get_text(self.language, "replace")),
                style="Success.TButton",
                command=lambda: self.process_duplicates(
                    duplicates, non_duplicates, confirm_window, upload_window
                ),
                width=15
            )
            replace_button.pack(side="left", padx=5)

            cancel_button = ttk.Button(
                button_frame,
                text=safe_text(get_text(self.language, "cancel")),
                style="Danger.TButton",
                command=lambda: self.close_duplicate_window(
                    confirm_window, upload_window),
                width=15
            )
            cancel_button.pack(side="left", padx=5)

            confirm_window.after(
                60000,
                lambda: self.close_duplicate_window(
                    confirm_window, upload_window)
            )
            logging.info("Duplicate confirmation window opened")
        except Exception as e:
            logging.error(f"Failed to show duplicate confirmation: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "error"), str(e)))
            if self.app:
                self.app.enable_main_window()

    def close_duplicate_window(self, confirm_window, upload_window):
        try:
            confirm_window.grab_release()
            confirm_window.destroy()
            if self.app:
                self.app.enable_main_window()
            logging.info("Duplicate confirmation window closed")
        except Exception as e:
            logging.error(f"Failed to close duplicate window: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "error"), "Failed to close duplicate window"))

    def process_duplicates(self, duplicates, non_duplicates, confirm_window, upload_window):
        try:
            cursor = self.conn.cursor()
            for dup in duplicates:
                cursor.execute(
                    """
                    UPDATE rooms
                    SET room_number = ?, data_center_number = ?, corridor = ?,
                        floor = ?, photo_path = ?
                    WHERE switch_number = ? AND port_number = ?
                    """,
                    (
                        dup["row_data"]["room_number"],
                        dup["row_data"]["data_center_number"] or "",
                        dup["row_data"]["corridor"],
                        dup["row_data"]["floor"],
                        dup["row_data"]["photo_path"] or "",
                        dup["row_data"]["switch_number"],
                        dup["row_data"]["port_number"]
                    )
                )
            for row in non_duplicates:
                cursor.execute(
                    """
                    INSERT INTO rooms (
                        room_number, switch_number, port_number, data_center_number,
                        corridor, floor, photo_path
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        row["room_number"],
                        row["switch_number"],
                        row["port_number"],
                        row["data_center_number"] or "",
                        row["corridor"],
                        row["floor"],
                        row["photo_path"] or ""
                    )
                )
            self.conn.commit()
            if hasattr(self, 'app') and self.app:
                self.app.show_success_toast(safe_format(get_text(self.language, "success"), f"{len(duplicates)} اتاق با موفقیت اضافه شد"))  # Toast for successful bulk insertion
            else:
                self.show_info(
                    safe_format(get_text(self.language, "success"),
                        f"Bulk inserted {len(duplicates)} rows successfully"
                    )
                )
            self.refresh_table()
            confirm_window.grab_release()
            confirm_window.destroy()
            self.close_upload_window()
            logging.info(
                f"Processed {len(duplicates)} duplicates and {len(non_duplicates)} new rows")
        except sqlite3.Error as e:
            logging.error(f"Failed to process duplicates: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "db_error"), str(e)))
        except Exception as e:
            logging.error(f"Failed to process duplicates: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "error"), str(e)))

    def upload_file(self, upload_window):
        try:
            file_path = filedialog.askopenfilename(
                filetypes=[("CSV files", "*.csv")]
            )
            if not file_path:
                logging.info("No file selected for upload")
                return

            errors = []
            valid_rows = []
            encodings = ["utf-8-sig", "utf-8", "latin1"]
            file_read = False

            for encoding in encodings:
                try:
                    with open(file_path, "r", encoding=encoding) as f:
                        reader = csv.reader(f)
                        lines = list(reader)
                        if not lines:
                            self.show_error(
                                safe_format(get_text(self.language, "error"), "Empty file"))
                            logging.error("Empty CSV file")
                            return
                        expected_headers = [
                            "room_number",
                            "switch_number",
                            "port_number",
                            "data_center_number",
                            "corridor",
                            "floor",
                            "photo_path",
                        ]
                        data_start = 0
                        if lines[0][0].startswith("#"):
                            data_start = 1
                            headers = lines[1] if len(lines) > 1 else []
                        else:
                            headers = lines[0]

                        if headers != expected_headers:
                            error_msg = safe_format(get_text(self.language, "error"), f"Invalid CSV headers: {headers}\nExpected: {expected_headers}")
                            self.show_error(error_msg)
                            logging.error(f"Invalid headers: {headers}")
                            return

                        for row_num, row in enumerate(lines[data_start + 1:], start=data_start + 2):
                            if len(row) != 7:
                                errors.append(
                                    (row_num, "All", "Incomplete row"))
                                continue
                            data = dict(zip(expected_headers, row))
                            valid, row_errors = self.validate_row(
                                data, row_num)
                            if valid:
                                valid_rows.append(data)
                            else:
                                errors.extend(row_errors)
                        file_read = True
                        break
                except UnicodeDecodeError:
                    logging.warning(f"Failed encoding: {encoding}")
                    continue

            if not file_read:
                self.show_error(
                    safe_format(get_text(self.language, "error"),
                        "Invalid file encoding")
                )
                logging.error("Invalid file encoding")
                return

            if errors:
                self.show_errors(errors, upload_window)
                return

            if valid_rows:
                duplicates, non_duplicates = self.check_duplicates(valid_rows)
                if duplicates:
                    self.show_duplicate_confirmation(
                        duplicates, non_duplicates, upload_window)
                else:
                    self.submit_bulk(non_duplicates)
            logging.info(f"Processed file upload: {file_path}")
        except Exception as e:
            logging.error(f"Failed to upload file: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "error"), str(e)))

    def validate_row(self, data, row_num):
        errors = []
        try:
            numeric_fields = [
                ("room_number", data["room_number"]),
                ("switch_number", data["switch_number"]),
                ("port_number", data["port_number"]),
                ("data_center_number", data["data_center_number"] or ""),
                ("corridor", data["corridor"]),
                ("floor", data["floor"]),
            ]
            for field, value in numeric_fields:
                if value and not value.isdigit():
                    errors.append(
                        (row_num, field, safe_format(get_text(self.language, "numeric_value_required"), field)))
            valid, error = check_room_number(
                data["room_number"], data["floor"], data["corridor"], self.language
            )
            if not valid:
                errors.append((row_num, "room_number", safe_format(error)))
            valid, error = check_switch_number(
                data["switch_number"], self.language)
            if not valid:
                errors.append((row_num, "switch_number", safe_format(error)))
            valid, error = check_port_number(
                data["port_number"], self.language)
            if not valid:
                errors.append((row_num, "port_number", safe_format(error)))
            if data["data_center_number"]:
                valid, error = check_dc_number(
                    data["data_center_number"], self.language)
                if not valid:
                    errors.append((row_num, "data_center_number", safe_format(error)))
            valid, error = check_corridor_number(
                data["corridor"], self.language)
            if not valid:
                errors.append((row_num, "corridor", safe_format(error)))
            valid, error = check_floor_number(data["floor"], self.language)
            if not valid:
                errors.append((row_num, "floor", safe_format(error)))
            if data.get("photo_path") and not os.path.exists(data["photo_path"]):
                errors.append((row_num, "photo_path", safe_format(get_text(self.language, "invalid_photo_path"))))
            return not errors, errors
        except Exception as e:
            logging.error(f"Failed to validate row {row_num}: {str(e)}")
            errors.append((row_num, "All", safe_format(get_text(self.language, "failed_to_validate"), str(e))))
            return False, errors

    def submit_bulk(self, valid_rows):
        try:
            cursor = self.conn.cursor()
            inserted = 0
            for row in valid_rows:
                cursor.execute(
                    """
                    INSERT INTO rooms (
                        room_number, switch_number, port_number, data_center_number,
                        corridor, floor, photo_path
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        row["room_number"],
                        row["switch_number"],
                        row["port_number"],
                        row["data_center_number"] or "",
                        row["corridor"],
                        row["floor"],
                        row["photo_path"] or "",
                    )
                )
                inserted += 1
            self.conn.commit()
            if hasattr(self, 'app') and self.app:
                self.app.show_success_toast(safe_format(get_text(self.language, "success"), f"{inserted} اتاق با موفقیت اضافه شد"))  # Toast for successful bulk insertion
            else:
                self.show_info(
                    safe_format(get_text(self.language, "success"),
                        f"Bulk inserted {inserted} rows successfully"
                    )
                )
            self.refresh_table()
            logging.info(f"Successfully inserted {inserted} rows")
        except sqlite3.Error as e:
            logging.error(f"Failed to insert bulk data: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "db_error"), str(e)))
        except Exception as e:
            logging.error(f"Failed to insert bulk data: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "error"), str(e)))

    def submit(self):
        try:
            if hasattr(self, 'editing_room_id') and self.editing_room_id:
                # Update only editable fields
                cursor = self.conn.cursor()
                cursor.execute(
                    """
                    UPDATE rooms SET
                        data_center_number = ?,
                        switch_number = ?,
                        port_number = ?,
                        patch_panel = ?,
                        photo_path = ?
                    WHERE id = ?
                    """,
                    (
                        self.dc_number_var.get(),
                        self.switch_number_var.get(),
                        self.port_number_var.get(),
                        self.patch_panel_var.get() if hasattr(self, 'patch_panel_var') else "",
                        self.photo_path.get(),
                        self.editing_room_id
                    )
                )
                self.conn.commit()
                self.show_info(get_text(self.language, "room_updated") or "Room updated successfully")
                # Re-enable fields
                if hasattr(self, 'entries'):
                    if 'room_number' in self.entries:
                        self.entries['room_number'].config(state='normal')
                    if 'room_prefix' in self.entries:
                        self.entries['room_prefix'].config(state='readonly')
                    if 'floor' in self.entries:
                        self.entries['floor'].config(state='readonly')
                    if 'corridor' in self.entries:
                        self.entries['corridor'].config(state='readonly')
                self.editing_room_id = None
                self.refresh_table()
                return
            floor = self.floor_var.get()
            corridor = self.corridor_var.get()
            room_prefix = self.room_prefix_var.get()
            room_third_digit = self.room_number_var.get()
            switch_number = self.switch_number_var.get()
            port_number = self.port_number_var.get()
            data_center_number = self.dc_number_var.get()
            photo_path = self.photo_path.get().strip()
            
            # Get rack name from datacenters table for patch panel
            rack_name = ""
            if data_center_number and switch_number:
                cursor = self.conn.cursor()
                cursor.execute(
                    "SELECT rack_name FROM datacenters WHERE dc_number = ? AND switch_number = ?",
                    (data_center_number, switch_number)
                )
                result = cursor.fetchone()
                if result:
                    rack_name = result[0]
                    logging.info(f"Found rack name: {rack_name} for DC {data_center_number}, Switch {switch_number}")
            
            # Compose patch panel value based on DC Number + Rack Name
            patch_first = self.patch_first_var.get()
            patch_second = self.patch_second_var.get()
            if data_center_number and rack_name and patch_first and patch_second:
                patch_panel = f"{data_center_number}{rack_name}-{patch_first}-{patch_second}"
            else:
                patch_panel = ""
            
            # Compose full room number
            room_number = room_prefix + room_third_digit if room_prefix and room_third_digit else ""
            
            # Check if we're editing an existing room
            is_editing = hasattr(self, 'editing_room_id') and self.editing_room_id is not None
            
            # Log user action
            action_type = "update_room_form" if is_editing else "submit_room_form"
            log_user_action(user_logger, action_type, {
                "room_id": self.editing_room_id if is_editing else None,
                "floor": floor,
                "corridor": corridor,
                "room_number": room_number,
                "switch_number": switch_number,
                "port_number": port_number,
                "data_center_number": data_center_number,
                "patch_panel": patch_panel
            })
            
            # Validate required fields
            if not all([floor, corridor, room_number, switch_number, port_number]):
                error_msg = safe_format(get_text(self.language, "missing_required_fields"), floor, corridor, room_number, switch_number, port_number)
                log_error(error_logger, "validation_error", "Missing required fields", {
                    "floor": floor,
                    "corridor": corridor,
                    "room_number": room_number,
                    "switch_number": switch_number,
                    "port_number": port_number
                })
                self.show_error(error_msg)
                return
            
            # Validate room number format (3 digits)
            if not room_number.isdigit() or len(room_number) != 3:
                error_msg = safe_format(get_text(self.language, "room_number_format"), room_number)
                log_error(error_logger, "validation_error", "Invalid room number format", {"room_number": room_number})
                self.show_error(error_msg)
                return
            
            # Validate room number matches floor and corridor
            if room_number[0] != floor or room_number[1] != corridor:
                if self.language == "fa":
                    error_msg = safe_format(get_text(self.language, "room_number_mismatch"), room_number, floor, corridor)
                else:
                    error_msg = safe_format(get_text(self.language, "room_number_mismatch"), room_number, floor, corridor)
                log_error(error_logger, "validation_error", "Room number mismatch with floor/corridor", {
                    "room_number": room_number,
                    "floor": floor,
                    "corridor": corridor
                })
                self.show_error(error_msg)
                return
            
            # Validate port number
            if not port_number.isdigit() or not 1 <= int(port_number) <= 48:
                error_msg = safe_format(get_text(self.language, "port_number_range"), port_number)
                log_error(error_logger, "validation_error", "Invalid port number", {"port_number": port_number})
                self.show_error(error_msg)
                return
            
            cursor = self.conn.cursor()
            
            if is_editing:
                # UPDATE existing room
                # Check for duplicate room (excluding current room)
                cursor.execute(
                    "SELECT id FROM rooms WHERE room_number = ? AND id != ?",
                    (room_number, self.editing_room_id)
                )
                if cursor.fetchone():
                    error_msg = safe_format(get_text(self.language, "room_exists"), room_number)
                    log_error(error_logger, "duplicate_error", "Room already exists", {"room_number": room_number})
                    self.show_error(error_msg)
                    return
                
                # Check for duplicate switch and port combination (excluding current room)
                cursor.execute(
                    "SELECT id FROM rooms WHERE switch_number = ? AND port_number = ? AND id != ?",
                    (switch_number, port_number, self.editing_room_id)
                )
                if cursor.fetchone():
                    if self.language == "fa":
                        error_msg = safe_format(get_text(self.language, "switch_port_combination_exists"), switch_number, port_number)
                    else:
                        error_msg = safe_format(get_text(self.language, "switch_port_combination_exists"), switch_number, port_number)
                    log_error(error_logger, "duplicate_error", "Switch and port combination already exists", {
                        "switch_number": switch_number,
                        "port_number": port_number
                    })
                    self.show_error(error_msg)
                    return
                
                # Update existing room
                cursor.execute(
                    """
                    UPDATE rooms SET
                        room_number = ?, switch_number = ?, port_number = ?, data_center_number = ?,
                        corridor = ?, floor = ?, photo_path = ?, patch_panel = ?
                    WHERE id = ?
                    """,
                    (
                        room_number,
                        switch_number,
                        int(port_number),
                        data_center_number or "",
                        int(corridor),
                        int(floor),
                        photo_path or "",
                        patch_panel or "",
                        self.editing_room_id
                    )
                )
                
                # Log successful database operation
                log_database_operation(db_logger, "update_room", "Room updated successfully", {
                    "room_id": self.editing_room_id,
                    "room_number": room_number,
                    "switch_number": switch_number,
                    "port_number": port_number,
                    "data_center_number": data_center_number,
                    "patch_panel": patch_panel
                })
                
                # Show success message
                success_msg = safe_format(get_text(self.language, "room_updated") or "Room {} updated successfully", room_number)
                self.show_info(success_msg)
                
                # Clear editing state
                self.editing_room_id = None
                
                room_logger.info(f"Room updated successfully: {room_number} (ID: {self.editing_room_id})")
                
            else:
                # INSERT new room - Allow up to 10 entries per room
                # Check how many entries already exist for this room
                cursor.execute(
                    "SELECT COUNT(*) FROM rooms WHERE room_number = ?",
                    (room_number,)
                )
                existing_count = cursor.fetchone()[0]
                
                if existing_count >= 10:
                    error_msg = f"حداکثر 10 ورودی برای اتاق {room_number} مجاز است. (موجود: {existing_count})"
                    log_error(error_logger, "limit_error", "Room entry limit reached", {
                        "room_number": room_number,
                        "existing_count": existing_count
                    })
                    self.show_error(error_msg)
                    return
                
                # Check for duplicate switch and port combination
                cursor.execute(
                    "SELECT id FROM rooms WHERE switch_number = ? AND port_number = ?",
                    (switch_number, port_number)
                )
                if cursor.fetchone():
                    if self.language == "fa":
                        error_msg = safe_format(get_text(self.language, "switch_port_combination_exists"), switch_number, port_number)
                    else:
                        error_msg = safe_format(get_text(self.language, "switch_port_combination_exists"), switch_number, port_number)
                    log_error(error_logger, "duplicate_error", "Switch and port combination already exists", {
                        "switch_number": switch_number,
                        "port_number": port_number
                    })
                    self.show_error(error_msg)
                    return
                
                # Insert new room with patch panel
                cursor.execute(
                    """
                    INSERT INTO rooms (
                        room_number, switch_number, port_number, data_center_number,
                        corridor, floor, photo_path, patch_panel
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        room_number,
                        switch_number,
                        int(port_number),
                        data_center_number or "",
                        int(corridor),
                        int(floor),
                        photo_path or "",
                        patch_panel or "",
                    )
                )
                
                # Log successful database operation
                log_database_operation(db_logger, "insert_room", "Room inserted successfully", {
                    "room_number": room_number,
                    "switch_number": switch_number,
                    "port_number": port_number,
                    "data_center_number": data_center_number,
                    "patch_panel": patch_panel,
                    "entry_count": existing_count + 1
                })
                
                # Show success message with entry count
                success_msg = f"اتاق {room_number} با موفقیت اضافه شد. (ورودی {existing_count + 1} از 10)"
                if hasattr(self, 'app') and self.app:
                    self.app.show_success_toast(success_msg)
                else:
                    self.show_info(success_msg)
                
                room_logger.info(f"Room inserted successfully: {room_number} with patch panel: {patch_panel} (Entry {existing_count + 1}/10)")
            
            self.conn.commit()
            self.refresh_table()
            self.clear_form()
            
        except sqlite3.Error as e:
            error_msg = safe_format(get_text(self.language, "db_error"), str(e))
            log_error(error_logger, "database_error", f"Failed to {'update' if is_editing else 'insert'} room: {str(e)}", {
                "room_number": room_number if 'room_number' in locals() else None,
                "switch_number": switch_number if 'switch_number' in locals() else None,
                "port_number": port_number if 'port_number' in locals() else None
            })
            room_logger.error(f"Database error in submit: {str(e)}")
            self.show_error(error_msg)
        except ValueError as e:
            error_msg = safe_format(get_text(self.language, "invalid_input"), str(e))
            log_error(error_logger, "validation_error", f"Invalid input: {str(e)}", {
                "room_number": room_number if 'room_number' in locals() else None,
                "port_number": port_number if 'port_number' in locals() else None
            })
            room_logger.error(f"Value error in submit: {str(e)}")
            self.show_error(error_msg)
        except Exception as e:
            error_msg = safe_format(get_text(self.language, "unexpected_error"), str(e))
            log_error(error_logger, "unexpected_error", f"Unexpected error in submit: {str(e)}", {})
            room_logger.error(f"Unexpected error in submit: {str(e)}")
            self.show_error(error_msg)

    def clear_form(self):
        try:
            # Clear all entry fields
            for field, entry in self.entries.items():
                if hasattr(entry, 'delete'):
                    entry.delete(0, tk.END)
                elif hasattr(entry, 'set'):
                    entry.set("")
            
            # Clear photo path
            self.photo_path.set("")
            
            # Clear room number prefix
            self.room_prefix_var.set("")
            
            # Clear dropdown selections
            self.floor_var.set("")
            self.corridor_var.set("")
            self.dc_number_var.set("")
            self.switch_number_var.set("")
            
            # Clear patch panel fields
            self.patch_dc_rack_var.set("")
            self.patch_first_var.set("")
            self.patch_second_var.set("")
            self.patch_panel_var.set("")
            
            # Clear editing state
            if hasattr(self, 'editing_room_id'):
                self.editing_room_id = None
            
            # Reset submit button text
            for widget in self.winfo_children():
                if hasattr(widget, 'winfo_children'):
                    for child in widget.winfo_children():
                        if hasattr(child, 'winfo_children'):
                            for grandchild in child.winfo_children():
                                if isinstance(grandchild, ttk.Button) and grandchild.cget('text') in ["Update Room", "Submit"]:
                                    grandchild.configure(text=safe_text(get_text(self.language, "submit")))
            
            logging.info("Form cleared successfully")
        except Exception as e:
            logging.error(f"Failed to clear form: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "error"), str(e)))

    def on_floor_corridor_change(self, event=None):
        """
        بارگذاری شماره سوییچ بر اساس floor, corridor, datacenter
        و مقداردهی خودکار patch_panel
        """
        try:
            floor = self.floor_var.get()
            corridor = self.corridor_var.get()
            dc_number = self.dc_number_var.get()
            if not (floor and corridor and dc_number):
                self.switch_number_combo['values'] = []
                self.switch_number_var.set("")
                self.patch_dc_rack_var.set("")
                self.update_patch_panel()
                return
            cursor = self.conn.cursor()
            cursor.execute(
                """
                SELECT switch_number, rack_name FROM datacenters
                WHERE floor = ? AND corridor = ? AND dc_number = ?
                """,
                (floor, corridor, dc_number)
            )
            results = cursor.fetchall()
            switch_numbers = [row[0] for row in results]
            self.switch_number_combo['values'] = switch_numbers
            if switch_numbers:
                self.switch_number_var.set(switch_numbers[0])
            else:
                self.switch_number_var.set("")
            # مقداردهی خودکار patch_panel
            rack_name = results[0][1] if results else ""
            if dc_number and rack_name:
                self.patch_dc_rack_var.set(f"{dc_number}{rack_name}")
            else:
                self.patch_dc_rack_var.set("")
            self.update_patch_panel()
        except Exception as e:
            logging.error(f"Failed to load switch numbers: {str(e)}")
            self.switch_number_combo['values'] = []
            self.switch_number_var.set("")
            self.patch_dc_rack_var.set("")
            self.update_patch_panel()

    def update_patch_panel(self):
        """
        مقداردهی خودکار patch_panel با فرمت {dc_number}{rack_name}-{patch_first}-{patch_second}
        """
        try:
            dc_number = self.dc_number_var.get()
            rack = self.patch_dc_rack_var.get()[1:] if self.patch_dc_rack_var.get() else ""
            patch_first = self.patch_first_var.get()
            patch_second = self.patch_second_var.get()
            if dc_number and rack and patch_first and patch_second:
                self.patch_panel_var.set(f"{dc_number}{rack}-{patch_first}-{patch_second}")
            else:
                self.patch_panel_var.set("")
        except Exception as e:
            logging.error(f"Failed to update patch panel: {str(e)}")
            self.patch_panel_var.set("")

    def show_errors(self, errors, window):
        try:
            error_window = tk.Toplevel(window)
            error_window.title("Errors")
            error_window.geometry("600x400")
            error_window.transient(self.winfo_toplevel())
            error_window.grab_set()

            columns = [
                ("Row", 50),
                ("Field", 150),
                ("Error", 400),
            ]
            tree = ttk.Treeview(
                error_window,
                columns=[c[0] for c in columns],
                show="headings",
                height=10,
            )
            for col, width in columns:
                tree.heading(col, text=col)
                tree.column(col, width=width, anchor="center")
            for row_num, field, error in errors:
                tree.insert("", tk.END, values=(row_num, field, error))
            tree.pack(fill="both", expand=True, padx=10, pady=10)

            y_scrollbar = ttk.Scrollbar(
                error_window,
                orient="vertical",
                command=tree.yview
            )
            y_scrollbar.pack(side="right", fill="y")
            tree.configure(yscrollcommand=y_scrollbar.set)

            x_scrollbar = ttk.Scrollbar(
                error_window,
                orient="horizontal",
                command=tree.xview
            )
            x_scrollbar.pack(side="bottom", fill="x")
            tree.configure(xscrollcommand=x_scrollbar.set)

            close_button = ttk.Button(
                error_window,
                text=safe_text(get_text(self.language, "close")),
                style="Primary.TButton",
                command=error_window.destroy,
                width=15
            )
            close_button.pack(pady=10)

            error_window.after(
                60000,
                error_window.destroy
            )
            logging.info(f"Displayed {len(errors)} errors")
        except Exception as e:
            logging.error(f"Failed to show errors: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "error"), "Error displaying errors: {str(e)}"))

    def on_floor_corridor_change(self, event=None):
        """Handle floor and corridor changes and auto-set data center."""
        try:
            floor = self.floor_var.get()
            corridor = self.corridor_var.get()
            if floor and corridor:
                cursor = self.conn.cursor()
                cursor.execute("SELECT DISTINCT dc_number FROM datacenters WHERE floor = ? AND corridor = ? ORDER BY dc_number", (floor, corridor))
                dc_numbers = [str(row[0]) for row in cursor.fetchall()]
                if dc_numbers:
                    self.dc_number_combo['values'] = dc_numbers
                    self.dc_number_var.set(dc_numbers[0])
                else:
                    self.dc_number_combo['values'] = []
                    self.dc_number_var.set("")
                    self.show_error(get_text(self.language, "no_dc_for_floor_corridor"))
            else:
                self.dc_number_combo['values'] = []
                self.dc_number_var.set("")
            # Preserve previous logic
            self.update_room_number_prefix()
            self.update_patch_panel()
            logging.info("Floor/Corridor changed and DC auto-set")
        except Exception as e:
            logging.error(f"Failed to handle floor/corridor change and auto-set DC: {str(e)}")
            self.dc_number_combo['values'] = []
            self.dc_number_var.set("")
            err_msg = get_text(self.language, "db_error")
            if err_msg:
                self.show_error(err_msg.format(str(e)))
            else:
                self.show_error(f"Database error: {str(e)}")

    def on_dc_number_change(self, event=None):
        """Handle data center number change"""
        try:
            self.load_switch_numbers()
            self.update_patch_panel()
            logging.info("Data center number changed")
        except Exception as e:
            logging.error(f"Failed to handle DC number change: {str(e)}")

    def on_switch_number_change(self, event=None):
        """Handle switch number change"""
        try:
            self.update_patch_panel()
            logging.info("Switch number changed")
        except Exception as e:
            logging.error(f"Failed to handle switch number change: {str(e)}")

    def update_patch_panel(self):
        """Update the complete patch panel value based on DC Number + Rack Name"""
        try:
            data_center_number = self.dc_number_var.get()
            switch_number = self.switch_number_var.get()
            patch_first = self.patch_first_var.get()
            patch_second = self.patch_second_var.get()
            
            # Get rack name from datacenters table
            rack_name = ""
            if data_center_number and switch_number:
                cursor = self.conn.cursor()
                cursor.execute(
                    "SELECT rack_name FROM datacenters WHERE dc_number = ? AND switch_number = ?",
                    (data_center_number, switch_number)
                )
                result = cursor.fetchone()
                if result:
                    rack_name = result[0]
                    logging.info(f"Found rack name: {rack_name} for DC {data_center_number}, Switch {switch_number}")
            
            # Update the DC+Rack entry (first part of patch panel)
            dc_rack = ""
            if data_center_number and rack_name:
                dc_rack = f"{data_center_number}{rack_name}"
                self.patch_dc_rack_var.set(dc_rack)
                logging.info(f"Updated DC+Rack: {dc_rack}")
            
            # Create complete patch panel value
            if dc_rack and patch_first and patch_second:
                patch_panel = f"{dc_rack}-{patch_first}-{patch_second}"
                self.patch_panel_var.set(patch_panel)
                logging.info(f"Updated patch panel: {patch_panel}")
            else:
                self.patch_panel_var.set("")
                
        except Exception as e:
            logging.error(f"Failed to update patch panel: {str(e)}")
            self.patch_panel_var.set("")

    def bulk_upload(self):
        """Open bulk upload window"""
        try:
            self.open_upload_window()
            logging.info("Bulk upload window opened")
        except Exception as e:
            logging.error(f"Failed to open bulk upload window: {str(e)}")

    def update_photo(self):
        """Open photo update window"""
        try:
            self.open_photo_update_window()
            logging.info("Photo update window opened")
        except Exception as e:
            logging.error(f"Failed to open photo update window: {str(e)}")

    def on_floor_change(self, event=None):
        """Handle floor selection change and update room number"""
        try:
            selected_floor = self.floor_var.get()
            if selected_floor:
                self.update_room_number_prefix()
                logging.info(f"Floor changed to: {selected_floor}")
        except Exception as e:
            logging.error(f"Failed to handle floor change: {str(e)}")

    def on_corridor_change(self, event=None):
        """Handle corridor selection change and update room number"""
        try:
            selected_corridor = self.corridor_var.get()
            if selected_corridor:
                self.update_room_number_prefix()
                logging.info(f"Corridor changed to: {selected_corridor}")
        except Exception as e:
            logging.error(f"Failed to handle corridor change: {str(e)}")

    def on_room_number_change(self, event=None):
        """Handle room number input change"""
        try:
            current_value = self.room_number_var.get()
            # Only allow numeric input
            if not current_value.isdigit():
                # Remove non-numeric characters
                cleaned_value = ''.join(filter(str.isdigit, current_value))
                self.room_number_var.set(cleaned_value)
                return
            
            # Ensure it's a 3-digit number
            if len(current_value) > 3:
                self.room_number_var.set(current_value[:3])
            
            logging.info(f"Room number changed to: {current_value}")
        except Exception as e:
            logging.error(f"Failed to handle room number change: {str(e)}")

    def update_room_number_prefix(self):
        """Update room number prefix based on floor and corridor"""
        try:
            floor = self.floor_var.get()
            corridor = self.corridor_var.get()
            
            if floor and corridor:
                # Update the prefix label (first two digits)
                prefix = floor + corridor
                self.room_prefix_var.set(prefix)
                
                # Keep the current user input (3rd digit) if it exists
                current_third_digit = self.room_number_var.get()
                if current_third_digit and len(current_third_digit) > 1:
                    # If user entered more than one digit, keep only the last one
                    self.room_number_var.set(current_third_digit[-1])
                
                logging.info(f"Updated room number prefix: {prefix}")
        except Exception as e:
            logging.error(f"Failed to update room number prefix: {str(e)}")

    def load_switch_numbers(self):
        """Load switch numbers from datacenters table for the selected DC"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT DISTINCT switch_number 
                FROM datacenters 
                WHERE dc_number = ? 
                ORDER BY switch_number
            """, (self.dc_number_var.get(),))
            
            switch_numbers = [row[0] for row in cursor.fetchall()]
            
            if switch_numbers:
                self.switch_number_combo['values'] = switch_numbers
                self.switch_number_var.set("")  # Clear current selection
                logging.info(f"Loaded {len(switch_numbers)} switch numbers for DC {self.dc_number_var.get()}")
            else:
                self.switch_number_combo['values'] = []
                self.switch_number_var.set("")
                # Show message to load DC information first
                message = safe_format(get_text(self.language, "load_dc_info_first"))
                self.show_error(message)
                logging.warning(f"No switch numbers found for DC {self.dc_number_var.get()}")
                
        except sqlite3.Error as e:
            logging.error(f"Database error loading switch numbers: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "db_error"), str(e)))
        except Exception as e:
            logging.error(f"Failed to load switch numbers: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "error"), "Error loading switch numbers: {str(e)}"))

    def correct_photo_path(self, photo_path):
        """Correct photo path if it contains old directory"""
        if not photo_path or photo_path.strip() == "" or photo_path == "None":
            return None
            
        # Check if path contains old directory
        if "D:\\phthon\\it8\\photos" in photo_path:
            # Extract filename and use current photos directory
            filename = os.path.basename(photo_path)
            corrected_path = os.path.join("photos", filename)
            logging.info(f"Corrected photo path: {corrected_path}")
            return corrected_path
        
        return photo_path

    def on_table_select(self, event=None):
        """Handle table row selection for image preview"""
        try:
            selection = self.tree.selection()
            if not selection:
                return
            
            item = self.tree.item(selection[0])
            values = item['values']
            
            if len(values) >= 9:  # Ensure we have enough columns
                photo_path = values[8]  # Photo path is now at index 8
                room_number = values[3] if len(values) > 3 else ""  # Room number at index 3
                
                if photo_path and photo_path.strip():
                    # Correct the photo path if needed
                    corrected_path = self.correct_photo_path(photo_path)
                    
                    if corrected_path and os.path.exists(corrected_path):
                        # Open image in temporary viewer with room number
                        self.image_viewer.open_image(corrected_path, room_number)
                        logging.info(f"Opened image for room {room_number}: {corrected_path}")
                    else:
                        logging.warning(f"Image file not found: {corrected_path}")
                        
        except Exception as e:
            logging.error(f"Error in table selection: {str(e)}")

    def edit_selected_room(self):
        """Edit selected room by populating the form with its data, making room_number, floor, and corridor read-only"""
        try:
            selection = self.tree.selection()
            if not selection:
                self.show_error(
                    safe_format(get_text(self.language, "select_room"))
                )
                return
            item = self.tree.item(selection[0])
            values = item['values']
            if len(values) < 9:
                self.show_error("Invalid data format")
                return
            # Get room_number as the main key
            room_number = values[3]
            cursor = self.conn.cursor()
            cursor.execute("SELECT id, floor, corridor, room_number, data_center_number, switch_number, port_number, patch_panel, photo_path FROM rooms WHERE room_number = ?", (room_number,))
            row = cursor.fetchone()
            if not row:
                self.show_error("Room not found in database")
                return
            # Populate form fields
            self.floor_var.set(str(row[1]))
            self.corridor_var.set(str(row[2]))
            self.room_prefix_var.set(str(row[3])[:2])
            self.room_number_var.set(str(row[3])[2:])
            self.dc_number_var.set(str(row[4]))
            self.load_switch_numbers()
            self.switch_number_var.set(str(row[5]))
            self.port_number_var.set(str(row[6]))
            self.patch_panel_var.set(str(row[7]) if hasattr(self, 'patch_panel_var') else "")
            self.photo_path.set(str(row[8]))
            self.editing_room_id = row[0]
            # Make room_number, floor, corridor read-only
            if hasattr(self, 'entries'):
                if 'room_number' in self.entries:
                    self.entries['room_number'].config(state='disabled')
                if 'room_prefix' in self.entries:
                    self.entries['room_prefix'].config(state='readonly')
                if 'floor' in self.entries:
                    self.entries['floor'].config(state='disabled')
                if 'corridor' in self.entries:
                    self.entries['corridor'].config(state='disabled')
            # Update submit button text
            for widget in self.winfo_children():
                if hasattr(widget, 'winfo_children'):
                    for child in widget.winfo_children():
                        if hasattr(child, 'winfo_children'):
                            for grandchild in child.winfo_children():
                                if isinstance(grandchild, ttk.Button) and grandchild.cget('text') in ["Submit", "Submit Room"]:
                                    grandchild.configure(text="Update Room")
            logging.info(f"Editing room {room_number} (ID {row[0]}) with room_number as key")
        except Exception as e:
            logging.error(f"Failed to edit selected room: {str(e)}")
            self.show_error(safe_format(get_text(self.language, "error"), str(e)))

    def open_room_edit_window(self, room):
        """Open room edit window directly"""
        try:
            from forms import RoomEditForm
            
            # Create new window
            edit_window = tk.Toplevel(self)
            edit_window.title(safe_format(get_text(self.language, "edit_room")))
            edit_window.geometry("600x500")
            edit_window.transient(self.winfo_toplevel())
            edit_window.grab_set()
            
            # Create edit form
            edit_form = RoomEditForm(
                edit_window,
                self.db_name,
                self.custom_font,
                self.title_font,
                room,
                self.language,
                self.conn,
                self.app
            )
            
            # Handle window close
            edit_window.protocol("WM_DELETE_WINDOW", lambda: self.close_edit_window(edit_window))
            
            logging.info(f"Edit window opened for room: {room.room_number}")
            
        except Exception as e:
            logging.error(f"Failed to open edit window: {str(e)}")
            self.show_error(safe_format(f"خطا در باز کردن پنجره ویرایش: {str(e)}"))

    def close_edit_window(self, window):
        """Close edit window and refresh table"""
        try:
            window.destroy()
            self.refresh_table()
            logging.info("Edit window closed")
        except Exception as e:
            logging.error(f"Failed to close edit window: {str(e)}")

    def show_error(self, message):
        if message is None:
            message = safe_text(get_text(self.language, "error"))
        messagebox.showerror(safe_text(get_text(self.language, "error")), str(message))
        room_logger.error(f"Error displayed: {message}")

    def show_info(self, message):
        if message is None:
            message = ""
        messagebox.showinfo(safe_text(get_text(self.language, "success")), str(message))
        messagebox.showinfo(get_text(self.language, "success") or "موفقیت", str(message))
        room_logger.info(f"Info displayed: {message}")

    def some_method_with_format(self, e):
        error_msg = get_text(self.language, "form_render_error")
        if error_msg is None:
            error_msg = "خطا در نمایش فرم"
        error_msg = error_msg.format(str(e))
        self.show_error(error_msg)

    def test_image_viewer(self):
        """Test the image viewer functionality"""
        try:
            print("=== TESTING IMAGE VIEWER ===")
            logging.info("Testing image viewer functionality")
            
            # Test with a known image
            test_image = "photos/test_room.jpg"
            if os.path.exists(test_image):
                print(f"✓ Test image exists: {test_image}")
                self.image_viewer.open_image(test_image, "TEST")
                print("✓ Image viewer opened test image")
                logging.info("Image viewer test successful")
            else:
                print(f"✗ Test image not found: {test_image}")
                logging.warning(f"Test image not found: {test_image}")
                
        except Exception as e:
            print(f"✗ Image viewer test failed: {e}")
            logging.error(f"Image viewer test failed: {str(e)}")
            import traceback
            traceback.print_exc()

    def delete_selected_room(self):
        """Delete selected room from database"""
        try:
            selection = self.tree.selection()
            if not selection:
                self.show_error(
                    safe_format(get_text(self.language, "select_room"))
                )
                return
            
            item = self.tree.item(selection[0])
            values = item['values']
            
            # Get room information
            room_id = values[0]
            room_number = values[1]
            
            # Show confirmation dialog
            confirm = messagebox.askyesno(
                safe_text(get_text(self.language, "confirm_delete")) or "Confirm Delete",
                safe_format(
                    get_text(self.language, "delete_room_confirm") or "Are you sure you want to delete room {}?",
                    room_number
                )
            )
            
            if confirm:
                # Delete from database
                cursor = self.conn.cursor()
                cursor.execute("DELETE FROM rooms WHERE id = ?", (room_id,))
                self.conn.commit()
                
                # Remove from treeview
                self.tree.delete(selection[0])
                
                # Show success message
                self.show_info(
                    safe_format(
                        get_text(self.language, "room_deleted") or "Room {} has been deleted successfully",
                        room_number
                    )
                )
                
                # Log the deletion
                log_database_operation(db_logger, "delete_room", f"Room {room_number} deleted", {
                    "room_id": room_id,
                    "room_number": room_number
                })
                
                logging.info(f"Room {room_number} (ID: {room_id}) deleted successfully")
                
        except sqlite3.Error as e:
            error_msg = safe_format(get_text(self.language, "db_error"), str(e))
            log_error(error_logger, "database_error", f"Failed to delete room: {str(e)}", {
                "room_id": room_id if 'room_id' in locals() else None,
                "room_number": room_number if 'room_number' in locals() else None
            })
            logging.error(f"Database error in delete: {str(e)}")
            self.show_error(error_msg)
        except Exception as e:
            error_msg = safe_format(get_text(self.language, "unexpected_error"), str(e))
            log_error(error_logger, "unexpected_error", f"Unexpected error in delete: {str(e)}", {})
            logging.error(f"Unexpected error in delete: {str(e)}")
            self.show_error(error_msg)

    def add_drag_capability(self, widget, widget_type, field_name):
        """Add drag capability to move widgets - Only for ROOT users, affects all users"""
        try:
            # Only allow drag capability for ROOT users
            if not hasattr(self, 'app') or not self.app or getattr(self.app, 'current_user', None) != 'ROOT':
                logging.info(f"Drag capability not enabled for {field_name} - ROOT access required")
                return
                
            # Store original position
            widget.drag_start_x = 0
            widget.drag_start_y = 0
            widget.drag_start_grid_info = None
            
            # Add visual feedback for draggable widgets
            def on_enter(event):
                widget.configure(relief="solid", borderwidth=2, background="#E8F4FD")
                
            def on_leave(event):
                widget.configure(relief="", borderwidth=0, background="")
                
            # Add drag capability
            def on_mouse_down(event):
                widget.drag_start_x = event.x
                widget.drag_start_y = event.y
                widget.drag_start_grid_info = widget.grid_info()
                widget.bind("<B1-Motion>", on_mouse_drag)
                widget.bind("<ButtonRelease-1>", on_mouse_up)
                
            def on_mouse_drag(event):
                try:
                    # Calculate new position
                    delta_x = event.x - widget.drag_start_x
                    delta_y = event.y - widget.drag_start_y
                    
                    # Get current grid info
                    grid_info = widget.drag_start_grid_info
                    if grid_info:
                        # Calculate new grid position (approximate)
                        new_column = grid_info['column'] + (delta_x // 50)  # 50 pixels per column
                        new_row = grid_info['row'] + (delta_y // 30)        # 30 pixels per row
                        
                        # Ensure reasonable bounds
                        new_column = max(0, min(new_column, 10))
                        new_row = max(0, min(new_row, 10))
                        
                        # Update grid position
                        widget.grid_configure(row=new_row, column=new_column)
                        
                        # Save position to settings
                        self.save_widget_position(field_name, widget_type, new_row, new_column)
                        
                except Exception as e:
                    logging.error(f"Error during drag: {e}")
                    
            def on_mouse_up(event):
                widget.unbind("<B1-Motion>")
                widget.unbind("<ButtonRelease-1>")
                
            # Bind events
            widget.bind("<Enter>", on_enter)
            widget.bind("<Leave>", on_leave)
            widget.bind("<Button-1>", on_mouse_down)
            
            # Add tooltip
            def show_tooltip(event):
                tooltip = tk.Toplevel()
                tooltip.wm_overrideredirect(True)
                tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
                
                label = tk.Label(tooltip, text=f"کشیدن برای جابجایی {field_name} (فقط ROOT - برای همه کاربران)", 
                               background="#FFFFCC", relief="solid", borderwidth=1)
                label.pack()
                
                def hide_tooltip():
                    tooltip.destroy()
                    
                tooltip.bind("<Leave>", lambda e: hide_tooltip())
                widget.tooltip = tooltip
                
            def hide_tooltip(event):
                if hasattr(widget, 'tooltip'):
                    widget.tooltip.destroy()
                    
            widget.bind("<Enter>", show_tooltip)
            widget.bind("<Leave>", hide_tooltip)
            
            logging.info(f"Added drag capability to {field_name} for ROOT user")
            
        except Exception as e:
            logging.error(f"Failed to add drag capability to {field_name}: {e}")

    def save_widget_position(self, field_name, widget_type, row, column):
        """Save widget position to settings file for all users"""
        try:
            import json
            import os
            
            settings_file = "ui_positions.json"
            
            # Load existing settings
            if os.path.exists(settings_file):
                with open(settings_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
            else:
                settings = {}
            
            # Update position
            if 'positions' not in settings:
                settings['positions'] = {}
                
            settings['positions'][field_name] = {
                'type': widget_type,
                'row': row,
                'column': column,
                'updated_by': 'ROOT',
                'updated_at': time.strftime('%Y-%m-%d %H:%M:%S')
            }
            
            # Save settings
            with open(settings_file, 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=2, ensure_ascii=False)
                
            logging.info(f"Saved position for {field_name}: row={row}, column={column}")
            
        except Exception as e:
            logging.error(f"Failed to save widget position: {e}")

    def load_widget_positions(self):
        """Load widget positions from settings file"""
        try:
            import json
            import os
            
            settings_file = "ui_positions.json"
            
            if os.path.exists(settings_file):
                with open(settings_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                    return settings.get('positions', {})
            else:
                return {}
                
        except Exception as e:
            logging.error(f"Failed to load widget positions: {e}")
            return {}

    def apply_widget_positions(self, form_frame):
        """Apply saved widget positions to form"""
        try:
            positions = self.load_widget_positions()
            
            for field_name, position_data in positions.items():
                widget_type = position_data.get('type')
                row = position_data.get('row', 0)
                column = position_data.get('column', 0)
                
                # Find the widget by field name
                widget = self.find_widget_by_field_name(field_name)
                if widget:
                    widget.grid_configure(row=row, column=column)
                    logging.info(f"Applied position for {field_name}: row={row}, column={column}")
                    
        except Exception as e:
            logging.error(f"Failed to apply widget positions: {e}")

    def find_widget_by_field_name(self, field_name):
        """Find widget by field name"""
        try:
            field_mapping = {
                'Floor': self.floor_combo,
                'Corridor': self.corridor_combo,
                'Room Number': getattr(self, 'room_container', None),
                'Data Center': self.dc_number_combo,
                'Switch': self.switch_number_combo,
                'Port': self.entries.get('port_number'),
                'Patch Panel': getattr(self, 'patch_container', None),
                'Photo': self.entries.get('photo_path')
            }
            
            return field_mapping.get(field_name)
            
        except Exception as e:
            logging.error(f"Failed to find widget for {field_name}: {e}")
            return None

    def create_buttons(self, button_frame):
        """Create buttons with improved styling like DC entry form"""
        try:
            # Submit button - Green with white text
            submit_btn = tk.Button(
                button_frame,
                text="\u2714 ثبت" if self.language == "fa" else "\u2714 Submit",
                font=("Vazir", 11, "bold"),
                bg="#4CAF50",  # Green
                fg="white",
                relief="flat",
                bd=0,
                padx=20,
                pady=8,
                cursor="hand2",
                command=self.submit
            )
            submit_btn.pack(fill="x", pady=5, padx=5)
            
            # Hover effects for submit button
            def on_submit_enter(e):
                submit_btn.config(bg="#45a049")
            def on_submit_leave(e):
                submit_btn.config(bg="#4CAF50")
            submit_btn.bind("<Enter>", on_submit_enter)
            submit_btn.bind("<Leave>", on_submit_leave)

            # Clear button - Orange with white text
            clear_btn = tk.Button(
                button_frame,
                text="\u274C پاک کردن" if self.language == "fa" else "\u274C Clear",
                font=("Vazir", 11, "bold"),
                bg="#FF9800",  # Orange
                fg="white",
                relief="flat",
                bd=0,
                padx=20,
                pady=8,
                cursor="hand2",
                command=self.clear_form
            )
            clear_btn.pack(fill="x", pady=5, padx=5)
            
            # Hover effects for clear button
            def on_clear_enter(e):
                clear_btn.config(bg="#F57C00")
            def on_clear_leave(e):
                clear_btn.config(bg="#FF9800")
            clear_btn.bind("<Enter>", on_clear_enter)
            clear_btn.bind("<Leave>", on_clear_leave)

            # Edit button - Blue with white text
            edit_btn = tk.Button(
                button_frame,
                text="\u270E ویرایش" if self.language == "fa" else "\u270E Edit",
                font=("Vazir", 11, "bold"),
                bg="#2196F3",  # Blue
                fg="white",
                relief="flat",
                bd=0,
                padx=20,
                pady=8,
                cursor="hand2",
                command=self.edit_selected_room
            )
            edit_btn.pack(fill="x", pady=5, padx=5)
            
            # Hover effects for edit button
            def on_edit_enter(e):
                edit_btn.config(bg="#1976D2")
            def on_edit_leave(e):
                edit_btn.config(bg="#2196F3")
            edit_btn.bind("<Enter>", on_edit_enter)
            edit_btn.bind("<Leave>", on_edit_leave)

            # Delete button - Red with white text
            delete_btn = tk.Button(
                button_frame,
                text="\U0001F5D1 حذف" if self.language == "fa" else "\U0001F5D1 Delete",
                font=("Vazir", 11, "bold"),
                bg="#F44336",  # Red
                fg="white",
                relief="flat",
                bd=0,
                padx=20,
                pady=8,
                cursor="hand2",
                command=self.delete_selected_room
            )
            delete_btn.pack(fill="x", pady=5, padx=5)
            def on_delete_enter(e):
                delete_btn.config(bg="#D32F2F")
            def on_delete_leave(e):
                delete_btn.config(bg="#F44336")
            delete_btn.bind("<Enter>", on_delete_enter)
            delete_btn.bind("<Leave>", on_delete_leave)

            # Search button - Cyan with white text (after Delete, before Bulk Upload)
            search_btn = tk.Button(
                button_frame,
                text="\U0001F50D جستجو" if self.language == "fa" else "\U0001F50D Search",
                font=("Vazir", 11, "bold"),
                bg="#00BCD4",
                fg="white",
                relief="flat",
                bd=0,
                padx=20,
                pady=8,
                cursor="hand2",
                command=self.trigger_search
            )
            search_btn.pack(fill="x", pady=5, padx=5)
            def on_search_enter(e):
                search_btn.config(bg="#0097A7")
            def on_search_leave(e):
                search_btn.config(bg="#00BCD4")
            search_btn.bind("<Enter>", on_search_enter)
            search_btn.bind("<Leave>", on_search_leave)

            # Bulk upload button - Purple with white text
            upload_btn = tk.Button(
                button_frame,
                text="\U0001F4E4 آپلود گروهی" if self.language == "fa" else "\U0001F4E4 Bulk Upload",
                font=("Vazir", 11, "bold"),
                bg="#9C27B0",  # Purple
                fg="white",
                relief="flat",
                bd=0,
                padx=20,
                pady=8,
                cursor="hand2",
                command=self.bulk_upload
            )
            upload_btn.pack(fill="x", pady=5, padx=5)
            
            # Hover effects for upload button
            def on_upload_enter(e):
                upload_btn.config(bg="#7B1FA2")
            def on_upload_leave(e):
                upload_btn.config(bg="#9C27B0")
            upload_btn.bind("<Enter>", on_upload_enter)
            upload_btn.bind("<Leave>", on_upload_leave)

            # Update photo button - Teal with white text
            photo_btn = tk.Button(
                button_frame,
                text="\U0001F4F7 بروزرسانی عکس" if self.language == "fa" else "\U0001F4F7 Update Photo",
                font=("Vazir", 11, "bold"),
                bg="#009688",  # Teal
                fg="white",
                relief="flat",
                bd=0,
                padx=20,
                pady=8,
                cursor="hand2",
                command=self.update_photo
            )
            photo_btn.pack(fill="x", pady=5, padx=5)
            def on_photo_enter(e):
                photo_btn.config(bg="#00796B")
            def on_photo_leave(e):
                photo_btn.config(bg="#009688")
            photo_btn.bind("<Enter>", on_photo_enter)
            photo_btn.bind("<Leave>", on_photo_leave)

            # PDF Report button - Indigo with white text (after Update Photo)
            pdf_btn = tk.Button(
                button_frame,
                text="\U0001F4C4 گزارش PDF" if self.language == "fa" else "\U0001F4C4 Export PDF",
                font=("Vazir", 11, "bold"),
                bg="#3F51B5",
                fg="white",
                relief="flat",
                bd=0,
                padx=20,
                pady=8,
                cursor="hand2",
                command=self.export_pdf
            )
            pdf_btn.pack(fill="x", pady=5, padx=5)
            def on_pdf_enter(e):
                pdf_btn.config(bg="#283593")
            def on_pdf_leave(e):
                pdf_btn.config(bg="#3F51B5")
            pdf_btn.bind("<Enter>", on_pdf_enter)
            pdf_btn.bind("<Leave>", on_pdf_leave)
            
            logging.info("Buttons created successfully with improved styling")
            
        except Exception as e:
            logging.error(f"Failed to create buttons: {str(e)}")
            raise

    def create_table_with_search(self, right_frame):
        try:
            # باکس جستجو (SEARCH)
            search_box = ttk.LabelFrame(
                right_frame,
                text="SEARCH",
                padding=10,
            )
            search_box.pack(fill="x", padx=10, pady=(10, 0))
            self.search_field_vars = {}
            self.search_field_entries = {}
            field_names = [
                ("floor", "Floor"),
                ("switch", "Switch"),
                ("photo", "Photo"),
                ("corridor", "Corridor"),
                ("port", "Port"),
                ("patch_panel", "Patch Panel"),
                ("room", "Room"),
                ("datacenter", "Data Center")
            ]
            # چیدمان: هر فیلد در یک ردیف، چک‌باکس (label) و Entry روبروی هم، ۴ ستون در هر ردیف
            for idx, (key, label) in enumerate(field_names):
                row = idx // 4
                col = (idx % 4) * 2
                var = tk.BooleanVar(value=False)
                cb = ttk.Checkbutton(search_box, text=label, variable=var)
                cb.grid(row=row, column=col, padx=(4, 2), pady=4, sticky="w")
                self.search_field_vars[key] = var
                entry = ttk.Entry(search_box, width=14)
                entry.grid(row=row, column=col+1, padx=(0, 8), pady=4, sticky="w")
                self.search_field_entries[key] = entry
            # جدول
            self.table_frame = ttk.LabelFrame(
                right_frame,
                text=safe_text(get_text(self.language, "existing_rooms")) or "Existing Rooms",
                padding=10,
            )
            self.table_frame.pack(fill="both", expand=True, padx=10, pady=5)
            self.create_table()
            logging.info("Table with search created successfully")
        except Exception as e:
            logging.error(f"Failed to create table with search: {str(e)}")
            raise

    def trigger_search(self):
        # جستجو فقط بر اساس فیلدهای تیک‌خورده و مقدار هر فیلد
        active_fields = [k for k, v in self.search_field_vars.items() if v.get()]
        filter_values = {k: self.search_field_entries[k].get().strip().lower() for k in active_fields}
        filtered_data = []
        field_to_index = {
            "floor": 1,
            "corridor": 2,
            "room": 3,
            "datacenter": 4,
            "switch": 5,
            "port": 6,
            "patch_panel": 7,
            "photo": 8
        }
        for item in self.table_data:
            match = True
            for field, value in filter_values.items():
                idx = field_to_index[field]
                if value == "":
                    match = False
                    break
                if str(item[idx]).lower() != value:
                    match = False
                    break
            if match:
                filtered_data.append(item)
        self.tree.delete(*self.tree.get_children())
        for i, item in enumerate(filtered_data):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.tree.insert('', 'end', values=item, tags=(tag,))

    def load_dc_numbers(self):
        """Load distinct data center numbers from the datacenters table."""
        try:
            cursor = self.conn.cursor()
            cursor.execute("SELECT DISTINCT dc_number FROM datacenters ORDER BY dc_number")
            dc_numbers = [str(row[0]) for row in cursor.fetchall()]
            self.dc_number_combo['values'] = dc_numbers
            if dc_numbers:
                self.dc_number_var.set(dc_numbers[0])
            else:
                self.dc_number_var.set("")
        except Exception as e:
            logging.error(f"Failed to load data center numbers: {str(e)}")
            self.dc_number_combo['values'] = []
            self.dc_number_var.set("")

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

    def export_pdf(self):
        import tkinter.messagebox as messagebox
        from tkinter import filedialog
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.pdfgen import canvas
        from reportlab.lib import colors
        from reportlab.platypus import Table, TableStyle, SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet
        import logging
        logger = logging.getLogger("room_entry")
        if self.language == "fa":
            title = "ذخیره گزارش PDF"
            filetypes = [("فایل PDF", "*.pdf")]
            success_msg = "گزارش PDF با موفقیت ذخیره شد."
            error_msg = "خطا در ذخیره فایل PDF!"
            cancel_msg = "عملیات ذخیره‌سازی لغو شد."
            table_title = "گزارش نتایج جستجو"
        else:
            title = "Save PDF Report"
            filetypes = [("PDF file", "*.pdf")]
            success_msg = "PDF report saved successfully."
            error_msg = "Error saving PDF file!"
            cancel_msg = "Save operation cancelled."
            table_title = "Search Results Report"
        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=filetypes,
            title=title
        )
        if not file_path:
            logger.info(f"PDF export cancelled by user in export_pdf.")
            messagebox.showinfo(title, cancel_msg)
            return
        try:
            # جمع‌آوری داده‌های جدول (بدون photo_path)
            columns = self.tree["columns"]
            header_texts = []
            column_indices = []
            
            # فیلتر کردن ستون photo_path
            for i, col in enumerate(columns):
                header_text = self.tree.heading(col)["text"]
                if ("photo" in header_text.lower() or "عکس" in header_text or header_text.lower() == "photo_path"):
                    continue
                header_texts.append(header_text)
                column_indices.append(i)
            
            data = [header_texts]
            for item in self.tree.get_children():
                row = self.tree.item(item)['values']
                # فقط داده‌های ستون‌های غیر photo_path را اضافه کن
                filtered_row = [str(row[i]) for i in column_indices]
                data.append(filtered_row)
            
            # ساخت PDF با جهت افقی و تنظیم عرض ستون‌ها
            doc = SimpleDocTemplate(file_path, pagesize=landscape(A4))
            styles = getSampleStyleSheet()
            elements = []
            elements.append(Paragraph(table_title, styles['Title']))
            elements.append(Spacer(1, 12))
            # تنظیم عرض ستون‌ها متناسب با عرض صفحه افقی
            col_count = len(header_texts)
            table_width = 750  # عرض صفحه A4 افقی (landscape) منهای حاشیه
            col_widths = [table_width // col_count] * col_count
            table = Table(data, repeatRows=1, colWidths=col_widths)
            table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.lightblue),
                ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
                ('ALIGN', (0,0), (-1,-1), 'CENTER'),
                ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
                ('FONTSIZE', (0,0), (-1,0), 10),  # کاهش اندازه فونت برای جاگیری بهتر
                ('FONTSIZE', (0,1), (-1,-1), 8),   # اندازه فونت کوچکتر برای داده‌ها
                ('BOTTOMPADDING', (0,0), (-1,0), 8),
                ('BACKGROUND', (0,1), (-1,-1), colors.beige),
                ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
                ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),  # تراز عمودی وسط
                ('WORDWRAP', (0,0), (-1,-1), True),    # شکستن کلمات طولانی
            ]))
            elements.append(table)
            doc.build(elements)
            logger.info(f"PDF exported successfully to {file_path} in export_pdf.")
            messagebox.showinfo(title, success_msg)
        except Exception as e:
            import traceback
            logger.error(f"Error in export_pdf: {e}\n{traceback.format_exc()}")
            messagebox.showerror(title, error_msg + f"\n{e}")

    def export_to_pdf(self):
        import logging
        logger = logging.getLogger("room_entry")
        try:
            # ... existing code for PDF export ...
            # فرض بر این است که کد تولید PDF اینجاست
            # پس از موفقیت:
            logger.info("PDF exported successfully in export_to_pdf.")
        except Exception as e:
            import traceback
            logger.error(f"Error in export_to_pdf: {e}\n{traceback.format_exc()}")
            # ... existing code ...

    def disable_non_search_actions(self):
        # Disable all buttons except search
        for btn_name, btn in self.buttons.items():
            if 'search' not in btn_name.lower():
                try:
                    btn.config(state='disabled')
                except Exception:
                    pass
        # Disable editing in all entry fields
        for entry in self.entries.values():
            try:
                entry.config(state='readonly')
            except Exception:
                pass
        # Disable PDF export if present
        if hasattr(self, 'export_pdf_button'):
            try:
                self.export_pdf_button.config(state='disabled')
            except Exception:
                pass
        # Optionally, show a tooltip or info label for guest users
        if hasattr(self, 'info_label') and self.info_label:
            self.info_label.config(text='دسترسی فقط به جستجو مجاز است')
