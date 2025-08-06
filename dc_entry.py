import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, PhotoImage
from lang import get_text
import logging
import re
from utils import setup_logging, log_error, log_user_action, log_database_operation
import csv
from datetime import datetime
import os
from typing import Any
import inspect
import traceback

# Setup comprehensive logging
loggers = setup_logging()
dc_logger = logging.getLogger('dc_entry')
error_logger = logging.getLogger('errors')
user_logger = logging.getLogger('user_actions')
db_logger = logging.getLogger('database')

# Also keep basic logging for backward compatibility
logging.basicConfig(
    filename=os.path.join(os.path.dirname(os.path.abspath(__file__)), "LOG", "dc_entry.log"),
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

class DataCenterEntryForm(ttk.Frame):
    def __init__(self, parent, db_name, custom_font, title_font, language, conn):
        super().__init__(parent)
        self.db_name = db_name
        self.custom_font = custom_font
        self.title_font = title_font
        self.language = language
        self.conn = conn
        self.selected_item = None
        self.tooltip = None
        self.original_data = []  # Store original data for search filtering
        self.pack(fill="both", expand=True, padx=10, pady=10)
        self.create_widgets()
        self.load_data()
        dc_logger.info("DataCenterEntryForm initialized with all new features")

    def create_widgets(self):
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
                text=get_text(self.language, "enter_hq_info") or "Enter HQ Information", 
                padding=10
            )
            form_frame.pack(fill="x", expand=False, padx=10, pady=10, anchor="n")
            form_frame.configure(width=400)
            form_frame.pack_propagate(False)

            # Configure grid weights for better alignment
            form_frame.grid_columnconfigure(0, weight=0, minsize=160)
            form_frame.grid_columnconfigure(1, weight=0, minsize=120)

            # Create form fields with improved styling
            self.create_form_fields(form_frame)
            
            # Create buttons with improved styling
            self.create_buttons(button_frame)
            
            # Create table with search
            self.create_table_with_search(right_frame)
            
            dc_logger.info("Widgets created successfully with improved layout")
            
        except Exception as e:
            log_error(error_logger, "create_widgets_error", f"Failed to create widgets: {str(e)}", {"function": "create_widgets", "traceback": traceback.format_exc()})
            dc_logger.error(f"Failed to create widgets: {str(e)}")
            messagebox.showerror(
                get_text(self.language, "error") or "Error",
                f"Error creating form: {str(e)}"
            )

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

    def create_form_fields(self, form_frame):
        """Create form fields with improved styling and minimal spacing"""
        try:
            # FLOOR - Label in column 0, Field in column 1
            floor_label = ttk.Label(
                form_frame, 
                text="🏢 Floor:",
                font=("Segoe UI", 9, "bold"),
                foreground="#34495E",  # Darker, clearer text color
                anchor="w"
            )
            floor_label.grid(row=0, column=0, padx=4, pady=2, sticky="w")  # Minimal spacing
            
            self.floor_var = tk.StringVar()
            self.floor_combo = ttk.Combobox(
                form_frame, 
                textvariable=self.floor_var,
                values=[str(i) for i in range(1, 7)],
                state="readonly",
                style="Soft.TCombobox",
                width=8  # Smaller width for consistency
            )
            self.floor_combo.grid(row=0, column=1, padx=1, pady=2, sticky="w")  # Minimal padding (1 space)
            self.floor_combo.bind("<<ComboboxSelected>>", self.on_floor_change)
            self.floor_combo.bind('<Enter>', lambda e: self.show_temp_tooltip(self.floor_combo, 'شماره طبقه را انتخاب کنید (۱ تا ۶)', 5000))
            dc_logger.info("Floor dropdown created with improved styling")

            # CORRIDOR - Label in column 0, Field in column 1 (moved 2 spaces forward)
            corridor_label = ttk.Label(
                form_frame, 
                text="🚪 Corridor:",
                font=("Segoe UI", 9, "bold"),
                foreground="#34495E",  # Darker, clearer text color
                anchor="w"
            )
            corridor_label.grid(row=1, column=0, padx=4, pady=2, sticky="w")  # Strategic spacing
            
            self.corridor_var = tk.StringVar()
            self.corridor_combo = ttk.Combobox(
                form_frame, 
                textvariable=self.corridor_var,
                values=[str(i) for i in range(1, 8)],
                state="readonly",
                style="Soft.TCombobox",
                width=8  # Same width as Floor
            )
            self.corridor_combo.grid(row=1, column=1, padx=3, pady=2, sticky="w")  # Strategic spacing (3px)
            self.corridor_combo.bind("<<ComboboxSelected>>", self.on_corridor_change)
            self.corridor_combo.bind('<Enter>', lambda e: self.show_temp_tooltip(self.corridor_combo, 'شماره راهرو را انتخاب کنید (۱ تا ۷)', 5000))
            dc_logger.info("Corridor dropdown created with improved styling")

            # DATA CENTER NUMBER - Label in column 0, Field in column 1 (moved 2 spaces forward)
            dc_label = ttk.Label(
                form_frame,
                text="🏢 Data Center:",
                font=("Segoe UI", 9, "bold"),
                foreground="#34495E",  # Darker, clearer text color
                anchor="w"
            )
            dc_label.grid(row=2, column=0, padx=4, pady=2, sticky="w")  # Strategic spacing
            
            self.dc_number_var = tk.StringVar()
            self.dc_number_combo = ttk.Combobox(
                form_frame, 
                textvariable=self.dc_number_var,
                values=[str(i) for i in range(1, 10)],
                state="readonly",
                style="Soft.TCombobox",
                width=8  # Same width as Floor
            )
            self.dc_number_combo.grid(row=2, column=1, padx=3, pady=2, sticky="w")  # Strategic spacing (3px)
            self.dc_number_combo.bind("<<ComboboxSelected>>", self.on_dc_number_change)
            self.dc_number_combo.bind('<Enter>', lambda e: self.show_temp_tooltip(self.dc_number_combo, 'شماره دیتاسنتر را انتخاب کنید (۱ تا ۹)', 5000))
            dc_logger.info("Data center number dropdown created with improved styling")

            # RACK NAME - Label in column 0, Field in column 1
            rack_label = ttk.Label(
                form_frame, 
                text="📦 Rack Name:",
                font=("Segoe UI", 9, "bold"),
                foreground="#34495E",  # Darker, clearer text color
                anchor="w"
            )
            rack_label.grid(row=3, column=0, padx=4, pady=2, sticky="w")  # Minimal spacing
            
            self.rack_name_var = tk.StringVar()
            self.rack_name_combo = ttk.Combobox(
                form_frame, 
                textvariable=self.rack_name_var,
                values=["A", "B"],
                state="readonly",
                style="Soft.TCombobox",
                width=8  # Same width as Floor
            )
            self.rack_name_combo.grid(row=3, column=1, padx=1, pady=2, sticky="w")  # Minimal padding (1 space)
            self.rack_name_combo.bind("<<ComboboxSelected>>", self.on_rack_name_change)
            self.rack_name_combo.bind('<Enter>', lambda e: self.show_temp_tooltip(self.rack_name_combo, 'نام رک را انتخاب کنید (A یا B)', 5000))
            dc_logger.info("Rack name dropdown created with improved styling")

            # SWITCH NUMBER - Label in column 0, Field in column 1
            switch_label = ttk.Label(
                form_frame, 
                text="🔌 Switch Number:",
                font=("Segoe UI", 9, "bold"),
                foreground="#34495E",  # Darker, clearer text color
                anchor="w"
            )
            switch_label.grid(row=4, column=0, padx=4, pady=2, sticky="w")  # Minimal spacing
            
            self.switch_number_var = tk.StringVar()
            self.switch_number_entry = ttk.Entry(
                form_frame, 
                textvariable=self.switch_number_var,
                style="Soft.TEntry",
                width=8  # Same width as other fields
            )
            self.switch_number_entry.grid(row=4, column=1, padx=1, pady=2, sticky="w")  # Minimal padding (1 space)
            self.switch_number_entry.bind("<KeyRelease>", self.on_switch_number_change)
            self.switch_number_entry.bind("<FocusOut>", self.validate_switch_number)
            self.switch_number_entry.bind('<Enter>', lambda e: self.show_temp_tooltip(self.switch_number_entry, 'شماره سوییچ را وارد کنید', 5000))
            dc_logger.info("Switch number entry created with improved styling")

            # Store entries for easy access
            self.entries = {
                "floor": self.floor_combo,
                "corridor": self.corridor_combo,
                "dc_number": self.dc_number_combo,
                "rack_name": self.rack_name_combo,
                "switch_number": self.switch_number_entry
            }
            
            dc_logger.info("Form fields created successfully with minimal spacing and improved layout")
            
        except Exception as e:
            log_error(error_logger, "create_form_fields_error", f"Failed to create form fields: {str(e)}", {"function": "create_form_fields", "traceback": traceback.format_exc()})
            dc_logger.error(f"Failed to create form fields: {str(e)}")
            messagebox.showerror(
                get_text(self.language, "error") or "Error",
                f"Error creating form fields: {str(e)}"
            )

    def create_buttons(self, button_frame):
        """Create buttons with improved styling and colors"""
        try:
            # Submit button - Green with white text
            submit_btn = tk.Button(
                button_frame,
                text="✅ Submit",
                font=("Segoe UI", 9, "bold"),
                bg="#27AE60",  # Soft green
                fg="white",
                relief="flat",
                bd=0,
                padx=15,
                pady=6,
                cursor="hand2",
                command=self.submit,
                width=12  # Smaller width for better proportion
            )
            submit_btn.pack(fill="x", pady=3, padx=3)
            
            # Hover effects for submit button
            def on_submit_enter(e):
                submit_btn.config(bg="#229954")
            def on_submit_leave(e):
                submit_btn.config(bg="#27AE60")
            submit_btn.bind("<Enter>", on_submit_enter)
            submit_btn.bind("<Leave>", on_submit_leave)

            # Update button - Blue with white text
            update_btn = tk.Button(
                button_frame,
                text="✏️ Edit",
                font=("Segoe UI", 9, "bold"),
                bg="#3498DB",  # Soft blue
                fg="white",
                relief="flat",
                bd=0,
                padx=15,
                pady=6,
                cursor="hand2",
                command=self.update_record,
                width=12  # Smaller width for better proportion
            )
            update_btn.pack(fill="x", pady=3, padx=3)
            
            # Hover effects for update button
            def on_update_enter(e):
                update_btn.config(bg="#2980B9")
            def on_update_leave(e):
                update_btn.config(bg="#3498DB")
            update_btn.bind("<Enter>", on_update_enter)
            update_btn.bind("<Leave>", on_update_leave)

            # Clear button - Gray with white text
            clear_btn = tk.Button(
                button_frame,
                text="🗑️ Clear",
                font=("Segoe UI", 9, "bold"),
                bg="#95A5A6",  # Soft gray
                fg="white",
                relief="flat",
                bd=0,
                padx=15,
                pady=6,
                cursor="hand2",
                command=self.clear_form,
                width=12  # Smaller width for better proportion
            )
            clear_btn.pack(fill="x", pady=3, padx=3)
            
            # Hover effects for clear button
            def on_clear_enter(e):
                clear_btn.config(bg="#7F8C8D")
            def on_clear_leave(e):
                clear_btn.config(bg="#95A5A6")
            clear_btn.bind("<Enter>", on_clear_enter)
            clear_btn.bind("<Leave>", on_clear_leave)

            # Delete button - Red with white text
            delete_btn = tk.Button(
                button_frame,
                text="❌ Delete",
                font=("Segoe UI", 9, "bold"),
                bg="#E74C3C",  # Soft red
                fg="white",
                relief="flat",
                bd=0,
                padx=15,
                pady=6,
                cursor="hand2",
                command=self.confirm_delete,
                width=12  # Smaller width for better proportion
            )
            delete_btn.pack(fill="x", pady=3, padx=3)
            
            # Hover effects for delete button
            def on_delete_enter(e):
                delete_btn.config(bg="#C0392B")
            def on_delete_leave(e):
                delete_btn.config(bg="#E74C3C")
            delete_btn.bind("<Enter>", on_delete_enter)
            delete_btn.bind("<Leave>", on_delete_leave)

            # PDF button - Purple with white text
            pdf_btn = tk.Button(
                button_frame,
                text="📤 PDF Report",
                font=("Segoe UI", 9, "bold"),
                bg="#9B59B6",  # Soft purple
                fg="white",
                relief="flat",
                bd=0,
                padx=15,
                pady=6,
                cursor="hand2",
                command=self.export_to_pdf,
                width=12  # Smaller width for better proportion
            )
            pdf_btn.pack(fill="x", pady=3, padx=3)
            
            # Hover effects for PDF button
            def on_pdf_enter(e):
                pdf_btn.config(bg="#8E44AD")
            def on_pdf_leave(e):
                pdf_btn.config(bg="#9B59B6")
            pdf_btn.bind("<Enter>", on_pdf_enter)
            pdf_btn.bind("<Leave>", on_pdf_leave)

            dc_logger.info("Buttons created with improved styling")
            
        except Exception as e:
            log_error(error_logger, "create_buttons_error", f"Failed to create buttons: {str(e)}", {"function": "create_buttons", "traceback": traceback.format_exc()})
            dc_logger.error(f"Failed to create buttons: {str(e)}")
            messagebox.showerror(
                get_text(self.language, "error") or "Error",
                f"Error creating buttons: {str(e)}"
            )

    def create_table_with_search(self, right_frame):
        """Create table with search functionality and improved styling"""
        try:
            # Search frame
            search_frame = ttk.Frame(right_frame)
            search_frame.pack(fill="x", padx=10, pady=5)
            
            search_var = tk.StringVar()
            search_entry = ttk.Entry(
                search_frame, 
                textvariable=search_var, 
                font=("Segoe UI", 9),
                style="Soft.TEntry"
            )
            search_entry.pack(fill="x", padx=5, pady=5)
            
            # Placeholder text
            placeholder_text = "جستجو..." if self.language=="fa" else "Search..."
            search_entry.insert(0, placeholder_text)
            search_entry.configure(foreground='grey')

            # Search filter for table
            def on_search(event=None):
                query = search_var.get().strip().lower()
                
                # If search field is empty or contains placeholder, show all records
                if not query or query == placeholder_text.lower():
                    # Show all records
                    self.tree.delete(*self.tree.get_children())
                    for i, item in enumerate(self.original_data):
                        tag = 'evenrow' if i % 2 == 0 else 'oddrow'
                        self.tree.insert('', 'end', values=item, tags=(tag,))
                    return
                
                # Filter records based on search query
                filtered_data = []
                for item in self.original_data:
                    # Check if any field contains the search query
                    if any(query in str(field).lower() for field in item):
                        filtered_data.append(item)
                
                # Clear and repopulate tree with filtered data
                self.tree.delete(*self.tree.get_children())
                for i, item in enumerate(filtered_data):
                    tag = 'evenrow' if i % 2 == 0 else 'oddrow'
                    self.tree.insert('', 'end', values=item, tags=(tag,))
            
            def on_focus_in(event):
                if search_entry.get() == placeholder_text:
                    search_entry.delete(0, tk.END)
                    search_entry.configure(foreground='black')
            
            def on_focus_out(event):
                if not search_entry.get():
                    search_entry.insert(0, placeholder_text)
                    search_entry.configure(foreground='grey')
            
            search_entry.bind("<KeyRelease>", on_search)
            search_entry.bind("<FocusIn>", on_focus_in)
            search_entry.bind("<FocusOut>", on_focus_out)

            # Table frame
            self.table_frame = ttk.LabelFrame(right_frame, text="Data Records", padding=10)
            self.table_frame.pack(fill="both", expand=True, padx=10, pady=5)

            columns = ("ID", "Floor", "Corridor", "DC Number", "Rack", "Switch Number")
            self.tree = ttk.Treeview(
                self.table_frame, 
                columns=columns, 
                show="headings", 
                height=12,  # Smaller height like room form
                style="Bold.Treeview"  # Use bold style
            )
            
            # Configure smaller column widths
            column_widths = {
                "ID": 40,
                "Floor": 60,
                "Corridor": 60,
                "DC Number": 70,
                "Rack": 50,
                "Switch Number": 80
            }
            
            for i, col in enumerate(columns):
                self.tree.heading(col, text=col)
                self.tree.column(col, width=column_widths[col], anchor="center")

            # Alternating row colors with better styling
            self.tree.tag_configure('oddrow', background='#F8F9FA')
            self.tree.tag_configure('evenrow', background='#FFFFFF')

            # Scrollbars
            scrollbar_y = ttk.Scrollbar(self.table_frame, orient="vertical", command=self.tree.yview)
            scrollbar_x = ttk.Scrollbar(self.table_frame, orient="horizontal", command=self.tree.xview)
            self.tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
            self.tree.pack(side="left", fill="both", expand=True)
            scrollbar_y.pack(side="right", fill="y")
            scrollbar_x.pack(side="bottom", fill="x")

            # Bind selection event
            self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

            # Add tooltips for fields
            self.add_tooltips()

            dc_logger.info("Table created with smaller columns and bold text")
            
        except Exception as e:
            dc_logger.error(f"Failed to create table: {str(e)}")
            raise

    def add_tooltips(self):
        """Add tooltips for form fields"""
        try:
            def add_tooltip(widget, text):
                def on_enter(e):
                    if self.tooltip:
                        self.tooltip.destroy()
                    self.tooltip = tk.Toplevel(widget)
                    self.tooltip.wm_overrideredirect(True)
                    x = widget.winfo_rootx() + 20
                    y = widget.winfo_rooty() + 20
                    self.tooltip.wm_geometry(f"+{x}+{y}")
                    label = tk.Label(
                        self.tooltip, 
                        text=text, 
                        background="#ffffe0", 
                        relief="solid", 
                        borderwidth=1, 
                        font=("Segoe UI", 9)
                    )
                    label.pack()
                def on_leave(e):
                    if self.tooltip:
                        self.tooltip.destroy()
                        self.tooltip = None
                widget.bind("<Enter>", on_enter)
                widget.bind("<Leave>", on_leave)

            add_tooltip(self.floor_combo, "Floor (1 to 6)")
            add_tooltip(self.corridor_combo, "Corridor (1 to 7)")
            add_tooltip(self.dc_number_combo, "Data Center Number (1 to 9)")
            add_tooltip(self.rack_name_combo, "Rack Name (A or B)")
            add_tooltip(self.switch_number_entry, "Switch Number: Rack A (first digit fixed), Rack B (first two digits fixed)")

            dc_logger.info("Tooltips added successfully")
            
        except Exception as e:
            dc_logger.error(f"Failed to add tooltips: {str(e)}")

    def export_to_pdf(self):
        """Export data to PDF with improved styling"""
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
            from reportlab.lib import colors
            filename = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")])
            if not filename:
                return
            columns = ("ID", "Floor", "Corridor", "DC Number", "Rack", "Switch Number")
            data: list[list[Any]] = [list(columns)]  # type: ignore
            for i, row in enumerate(self.tree.get_children()):
                values = list(self.tree.item(row)["values"])
                if not values:
                    continue
                data.append(values)  # type: ignore
            doc = SimpleDocTemplate(filename, pagesize=A4)
            table = Table(data)
            style = TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ])
            table.setStyle(style)
            doc.build([table])
            self.show_toast("PDF report saved successfully!" if self.language=="en" else "گزارش PDF با موفقیت ذخیره شد", "#2E7D32")
        except Exception as e:
            self.show_toast(str(e), "#C62828")

    def confirm_delete(self):
        """Show confirmation dialog before delete"""
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this record?"):
            self.delete_selected()

    def show_toast(self, msg, color):
        """Show colored toast/popup for success/error"""
        toast = tk.Toplevel(self)
        toast.overrideredirect(True)
        toast.geometry(f"300x40+{self.winfo_rootx()+100}+{self.winfo_rooty()+100}")
        label = tk.Label(toast, text=msg, bg=color, fg="white", font=("Segoe UI", 10, "bold"))
        label.pack(fill="both", expand=True)
        self.after(2000, toast.destroy)

    def on_floor_change(self, event=None):
        """Handle floor selection change"""
        try:
            selected_floor = self.floor_var.get()
            dc_logger.info(f"Floor changed to: {selected_floor}")
            log_user_action(dc_logger, f"Floor selection: {selected_floor}")
        except Exception as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "on_floor_change",
                f"Floor change error: {str(e)}",
                {
                    "module": __name__,
                    "function": current_func,
                    "floor": selected_floor
                }
            )

    def on_corridor_change(self, event=None):
        """Handle corridor selection change"""
        try:
            selected_corridor = self.corridor_var.get()
            dc_logger.info(f"Corridor changed to: {selected_corridor}")
            log_user_action(dc_logger, f"Corridor selection: {selected_corridor}")
        except Exception as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "on_corridor_change",
                f"Corridor change error: {str(e)}",
                {
                    "module": __name__,
                    "function": current_func,
                    "corridor": selected_corridor
                }
            )

    def on_dc_number_change(self, event=None):
        """Handle data center number selection change"""
        try:
            selected_dc = self.dc_number_var.get()
            dc_logger.info(f"Data center number changed to: {selected_dc}")
            log_user_action(dc_logger, f"DC Number selection: {selected_dc}")
            # Auto-fill switch number based on rack name and DC number
            self.auto_fill_switch_number()
        except Exception as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "on_dc_number_change",
                f"DC number change error: {str(e)}",
                {
                    "module": __name__,
                    "function": current_func,
                    "dc_number": selected_dc
                }
            )

    def on_rack_name_change(self, event=None):
        """Handle rack name selection change"""
        try:
            selected_rack = self.rack_name_var.get()
            dc_logger.info(f"Rack name changed to: {selected_rack}")
            log_user_action(dc_logger, f"Rack selection: {selected_rack}")
            # Auto-fill switch number based on rack name and DC number
            self.auto_fill_switch_number()
        except Exception as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "on_rack_name_change",
                f"Rack name change error: {str(e)}",
                {
                    "module": __name__,
                    "function": current_func,
                    "rack_name": selected_rack
                }
            )

    def on_switch_number_change(self, event=None):
        """Handle switch number input change"""
        try:
            # Allow numeric input and range format (e.g., 81-85)
            current_value = self.switch_number_var.get()
            
            # Remove non-numeric characters except dash
            cleaned_value = re.sub(r'[^0-9-]', '', current_value)
            
            if cleaned_value != current_value:
                self.switch_number_var.set(cleaned_value)
                dc_logger.info(f"Switch number cleaned: {cleaned_value}")
                return
            
            # Check if it's a range (don't modify ranges)
            if "-" in cleaned_value:
                return
            
            # For single numbers, enforce fixed parts based on rack
            rack_name = self.rack_name_var.get()
            dc_number = self.dc_number_var.get()
            
            if not rack_name or not dc_number:
                return
            
            if len(cleaned_value) >= 1:
                if rack_name == "A":
                    # For Rack A: first digit must be DC number
                    if cleaned_value[0] != dc_number:
                        # Replace first digit with DC number
                        corrected_value = dc_number + cleaned_value[1:] if len(cleaned_value) > 1 else dc_number
                        self.switch_number_var.set(corrected_value)
                        dc_logger.info(f"Corrected switch number for Rack A: {corrected_value}")
                        
                elif rack_name == "B":
                    # For Rack B: first two digits must be "1" + DC number
                    if len(cleaned_value) >= 2:
                        if cleaned_value[0] != "1" or cleaned_value[1] != dc_number:
                            # Replace first two digits with "1" + DC number
                            corrected_value = "1" + dc_number + cleaned_value[2:] if len(cleaned_value) > 2 else "1" + dc_number
                            self.switch_number_var.set(corrected_value)
                            dc_logger.info(f"Corrected switch number for Rack B: {corrected_value}")
                    else:
                        # If less than 2 digits, auto-fill
                        self.auto_fill_switch_number()
                        
        except Exception as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "on_switch_number_change",
                f"dc_entry",
                {
                    "module": __name__,
                    "function": current_func,
                    "error": str(e)
                }
            )

    def auto_fill_switch_number(self):
        """Auto-fill switch number based on rack name and DC number rules"""
        try:
            rack_name = self.rack_name_var.get()
            dc_number = self.dc_number_var.get()
            
            if not rack_name or not dc_number:
                return
                
            current_switch = self.switch_number_var.get()
            
            if rack_name == "A":
                # For rack A: DC number (fixed) + user input (editable part)
                if current_switch and len(current_switch) >= 1:
                    # Extract only the editable part (after first digit)
                    editable_part = current_switch[1:] if len(current_switch) > 1 else ""
                    # Ensure minimum 2 digits total
                    if len(editable_part) < 1:
                        editable_part = "0"
                    new_switch = dc_number + editable_part
                else:
                    # Default: DC number + 0
                    new_switch = dc_number + "0"
                    
            elif rack_name == "B":
                # For rack B: 1 + DC number (fixed) + user input (editable part)
                if current_switch and len(current_switch) >= 2:
                    # Extract only the editable part (after first two digits)
                    editable_part = current_switch[2:] if len(current_switch) > 2 else ""
                    # Ensure minimum 3 digits total
                    if len(editable_part) < 1:
                        editable_part = "0"
                    new_switch = "1" + dc_number + editable_part
                else:
                    # Default: 1 + DC number + 0
                    new_switch = "1" + dc_number + "0"
            else:
                return
                
            # Ensure max 3 digits
            if len(new_switch) > 3:
                new_switch = new_switch[:3]
                
            # Ensure minimum 2 digits
            if len(new_switch) < 2:
                new_switch = new_switch + "0"
                
            self.switch_number_var.set(new_switch)
            dc_logger.info(f"Auto-filled switch number: {new_switch} (rack: {rack_name}, DC: {dc_number})")
            
        except Exception as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "auto_fill_switch_number",
                "dc_entry",
                {
                    "module": __name__,
                    "function": current_func,
                    "error": str(e)
                }
            )

    def validate_switch_number(self, event=None):
        """Validate switch number format and range"""
        try:
            switch_number = self.switch_number_var.get().strip()
            
            if not switch_number:
                return True
                
            # Check if it's a range (e.g., 81-85)
            if "-" in switch_number:
                parts = switch_number.split("-")
                if len(parts) != 2:
                    messagebox.showerror(
                        get_text(self.language, "error") or "Error",
                        "Invalid range format. Use format like: 81-85"
                    )
                    return False
                
                start, end = parts[0].strip(), parts[1].strip()
                if not start.isdigit() or not end.isdigit():
                    messagebox.showerror(
                        get_text(self.language, "error") or "Error",
                        "Range values must be numeric"
                    )
                    return False
                
                start_val, end_val = int(start), int(end)
                
                # Check minimum 2 digits (10-99) and maximum 3 digits (100-999)
                if not 10 <= start_val <= 999 or not 10 <= end_val <= 999:
                    messagebox.showerror(
                        get_text(self.language, "error") or "Error",
                        "Range values must be between 10 and 999 (minimum 2 digits)"
                    )
                    return False
                
                if start_val >= end_val:
                    messagebox.showerror(
                        get_text(self.language, "error") or "Error",
                        "Start value must be less than end value"
                    )
                    return False
                
                dc_logger.info(f"Switch number range validated: {start_val}-{end_val}")
                return True
            else:
                # Single number validation
                if not switch_number.isdigit():
                    messagebox.showerror(
                        get_text(self.language, "error") or "Error",
                        get_text(self.language, "switch_number_format_error") or "Switch number must be numeric only"
                    )
                    dc_logger.error(f"Invalid switch number format: {switch_number}")
                    return False
                    
                # Check minimum 2 digits (10-99) and maximum 3 digits (100-999)
                switch_val = int(switch_number)
                if not 10 <= switch_val <= 999:
                    messagebox.showerror(
                        get_text(self.language, "error") or "Error",
                        get_text(self.language, "switch_number_range_error") or "Switch number must be between 10 and 999 (minimum 2 digits)"
                    )
                    dc_logger.error(f"Switch number out of range: {switch_val}")
                    return False
                    
                dc_logger.info(f"Switch number validated: {switch_number}")
                return True
            
        except Exception as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "validate_switch_number",
                "dc_entry",
                {
                    "module": __name__,
                    "function": current_func,
                    "error": str(e)
                }
            )
            return False

    def clear_form(self):
        """Clear all form fields"""
        try:
            self.floor_var.set("")
            self.corridor_var.set("")
            self.dc_number_var.set("")
            self.rack_name_var.set("")
            self.switch_number_var.set("")
            self.selected_item = None
            dc_logger.info("HQ information form cleared")
            log_user_action(dc_logger, "HQ Information Form cleared")
        except Exception as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "clear_form",
                f"Clear form error: {str(e)}",
                {
                    "module": __name__,
                    "function": current_func
                }
            )

    def load_data(self):
        """Load data from database into table"""
        try:
            # Clear existing items
            for item in self.tree.get_children():
                self.tree.delete(item)
            
            # Fetch data from database
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT id, floor, corridor, dc_number, rack_name, switch_number 
                FROM datacenters 
                ORDER BY floor, corridor, dc_number, rack_name, switch_number
            """)
            
            records = cursor.fetchall()
            
            # Store original data for search functionality
            self.original_data = records
            
            # Insert data into tree with alternating row colors
            for i, record in enumerate(records):
                tag = 'evenrow' if i % 2 == 0 else 'oddrow'
                self.tree.insert("", "end", values=record, tags=(tag,))
            
            dc_logger.info(f"Loaded {len(records)} records into table")
            
        except Exception as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "load_data",
                "dc_entry",
                {
                    "module": __name__,
                    "function": current_func,
                    "error": str(e)
                }
            )
            self.show_toast(f"خطا در بارگذاری داده‌ها: {str(e)}" if self.language == "fa" else f"Error loading data: {str(e)}", "#F44336")

    def on_tree_select(self, event=None):
        """Handle table row selection"""
        try:
            selection = self.tree.selection()
            if selection:
                item = self.tree.item(selection[0])
                values = item['values']
                
                # Store selected item ID
                self.selected_item = values[0]
                
                # Fill form with selected data
                self.floor_var.set(str(values[1]))
                self.corridor_var.set(str(values[2]))
                self.dc_number_var.set(str(values[3]))
                self.rack_name_var.set(str(values[4]))
                self.switch_number_var.set(str(values[5]))
                
                dc_logger.info(f"Selected record ID: {self.selected_item}")
                
        except Exception as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "on_tree_select",
                "dc_entry",
                {
                    "module": __name__,
                    "function": current_func,
                    "error": str(e)
                }
            )

    def delete_selected(self):
        """Delete selected record"""
        try:
            if not self.selected_item:
                self.show_toast("لطفاً یک رکورد را انتخاب کنید" if self.language == "fa" else "Please select a record to delete", "#FF9800")
                return
            
            # Confirm deletion
            result = messagebox.askyesno(
                "تایید حذف" if self.language == "fa" else "Confirm Delete",
                "آیا مطمئن هستید که می‌خواهید این رکورد را حذف کنید؟" if self.language == "fa" else "Are you sure you want to delete this record?"
            )
            
            if result:
                cursor = self.conn.cursor()
                cursor.execute("DELETE FROM datacenters WHERE id = ?", (self.selected_item,))
                self.conn.commit()
                
                # Log database operation
                log_database_operation(
                    "DELETE", 
                    "datacenters", 
                    f"ID: {self.selected_item}",
                    "database"
                )
                
                self.show_toast("رکورد با موفقیت حذف شد" if self.language == "fa" else "Record deleted successfully", "#4CAF50")
                
                # Clear form and reload data
                self.clear_form()
                self.load_data()
                
                dc_logger.info(f"Deleted record ID: {self.selected_item}")
                
        except Exception as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "delete_selected",
                "dc_entry",
                {
                    "module": __name__,
                    "function": current_func,
                    "error": str(e)
                }
            )
            self.show_toast(f"خطا در حذف رکورد: {str(e)}" if self.language == "fa" else f"Error deleting record: {str(e)}", "#F44336")

    def update_record(self):
        """Update selected record"""
        try:
            if not self.selected_item:
                self.show_toast("لطفاً یک رکورد را انتخاب کنید" if self.language == "fa" else "Please select a record to update", "#FF9800")
                return
            
            # Validate form data
            if not self.validate_form_data():
                return
            
            # Get form data
            floor = int(self.floor_var.get())
            corridor = int(self.corridor_var.get())
            dc_number = self.dc_number_var.get()
            rack_name = self.rack_name_var.get()
            switch_number = self.switch_number_var.get()
            
            # Update database
            cursor = self.conn.cursor()
            cursor.execute("""
                UPDATE datacenters 
                SET floor = ?, corridor = ?, dc_number = ?, rack_name = ?, switch_number = ?
                WHERE id = ?
            """, (floor, corridor, dc_number, rack_name, switch_number, self.selected_item))
            
            self.conn.commit()
            
            # Log database operation
            log_database_operation(
                "UPDATE", 
                "datacenters", 
                f"ID: {self.selected_item}, Floor: {floor}, Corridor: {corridor}, DC: {dc_number}, Rack: {rack_name}, Switch: {switch_number}",
                "database"
            )
            
            self.show_toast("رکورد با موفقیت بروزرسانی شد" if self.language == "fa" else "Record updated successfully", "#4CAF50")
            
            # Clear form and reload data
            self.clear_form()
            self.load_data()
            
            dc_logger.info(f"Updated record ID: {self.selected_item}")
            
        except Exception as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "update_record",
                "dc_entry",
                {
                    "module": __name__,
                    "function": current_func,
                    "error": str(e)
                }
            )
            self.show_toast(f"خطا در بروزرسانی رکورد: {str(e)}" if self.language == "fa" else f"Error updating record: {str(e)}", "#F44336")

    def export_to_csv(self):
        """Export data to CSV file"""
        try:
            # Get file path
            file_path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                title="Save CSV Report"
            )
            
            if not file_path:
                return
            
            # Fetch all data
            cursor = self.conn.cursor()
            cursor.execute("""
                SELECT floor, corridor, dc_number, rack_name, switch_number 
                FROM datacenters 
                ORDER BY floor, corridor, dc_number, rack_name, switch_number
            """)
            
            records = cursor.fetchall()
            
            # Write to CSV
            with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.writer(csvfile)
                
                # Write header
                writer.writerow(['Floor', 'Corridor', 'Data Center Number', 'Rack Name', 'Switch Number'])
                
                # Write data
                writer.writerows(records)
            
            messagebox.showinfo(
                "Success",
                f"Data exported to {file_path}"
            )
            
            dc_logger.info(f"Data exported to CSV: {file_path}")
            
        except Exception as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "export_to_csv",
                "dc_entry",
                {
                    "module": __name__,
                    "function": current_func,
                    "error": str(e)
                }
            )
            messagebox.showerror(
                get_text(self.language, "error") or "Error",
                f"Error exporting data: {str(e)}"
            )

    def validate_form_data(self):
        """Validate all form data"""
        try:
            # Get all field values
            floor = self.floor_var.get().strip()
            corridor = self.corridor_var.get().strip()
            dc_number = self.dc_number_var.get().strip()
            rack_name = self.rack_name_var.get().strip()
            switch_number = self.switch_number_var.get().strip()

            # Validate all fields are filled
            if not all([floor, corridor, dc_number, rack_name, switch_number]):
                self.show_toast("لطفاً همه فیلدها را پر کنید" if self.language == "fa" else "Please fill all fields", "#FF9800")
                dc_logger.error("Validation failed: Missing fields")
                return False

            # Validate rack name
            if rack_name not in ["A", "B"]:
                self.show_toast("نام رک باید A یا B باشد" if self.language == "fa" else "Rack name must be A or B", "#F44336")
                dc_logger.error(f"Invalid rack name: {rack_name}")
                return False

            # Validate switch number
            if not self.validate_switch_number():
                return False

            # Convert to integers for validation
            floor_val = int(floor)
            corridor_val = int(corridor)
            dc_number_val = int(dc_number)

            # Validate ranges
            if not 1 <= floor_val <= 6:
                self.show_toast("طبقه باید بین 1 تا 6 باشد" if self.language == "fa" else "Floor must be between 1 and 6", "#F44336")
                dc_logger.error(f"Invalid floor: {floor}")
                return False

            if not 1 <= corridor_val <= 7:
                self.show_toast("راهرو باید بین 1 تا 7 باشد" if self.language == "fa" else "Corridor must be between 1 and 7", "#F44336")
                dc_logger.error(f"Invalid corridor: {corridor}")
                return False

            if not 1 <= dc_number_val <= 9:
                self.show_toast("شماره دیتاسنتر باید بین 1 تا 9 باشد" if self.language == "fa" else "Data Center Number must be between 1 and 9", "#F44336")
                dc_logger.error(f"Invalid DC number: {dc_number}")
                return False

            return True
            
        except Exception as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "validate_form_data",
                "dc_entry",
                {
                    "module": __name__,
                    "function": current_func,
                    "error": str(e)
                }
            )
            return False

    def process_switch_range(self, switch_input):
        """Process switch number range and return list of individual numbers"""
        try:
            if "-" in switch_input:
                # Range format (e.g., 81-85)
                start, end = map(int, switch_input.split("-"))
                return list(range(start, end + 1))
            else:
                # Single number
                return [int(switch_input)]
        except Exception as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "process_switch_range",
                "dc_entry",
                {
                    "module": __name__,
                    "function": current_func,
                    "error": str(e)
                }
            )
            return []

    def submit(self):
        """Submit the form data"""
        try:
            # Validate form data
            if not self.validate_form_data():
                return
            
            # Get form data
            floor = int(self.floor_var.get())
            corridor = int(self.corridor_var.get())
            dc_number = self.dc_number_var.get()
            rack_name = self.rack_name_var.get()
            switch_number_input = self.switch_number_var.get()
            
            # Log user action
            log_user_action(user_logger, "submit_hq_form", {
                "floor": floor,
                "corridor": corridor,
                "dc_number": dc_number,
                "rack_name": rack_name,
                "switch_number_input": switch_number_input
            })
            
            # Process switch number(s)
            switch_numbers = self.process_switch_range(switch_number_input)
            
            if not switch_numbers:
                error_msg = "فرمت شماره سوئیچ نامعتبر است" if self.language == "fa" else "Invalid switch number format"
                log_error(error_logger, "validation_error", "Invalid switch number format", {
                    "switch_number_input": switch_number_input
                })
                self.show_toast(error_msg, "#F44336")
                return
            
            cursor = self.conn.cursor()
            inserted_count = 0
            
            # Insert each switch number as separate record
            for switch_num in switch_numbers:
                # Check for existing record
                cursor.execute(
                    """
                    SELECT id FROM datacenters 
                    WHERE floor = ? AND corridor = ? AND dc_number = ? 
                    AND rack_name = ? AND switch_number = ?
                    """,
                    (floor, corridor, dc_number, rack_name, str(switch_num))
                )
                
                if cursor.fetchone():
                    dc_logger.warning(f"Duplicate record found: Floor {floor}, Corridor {corridor}, DC {dc_number}, Rack {rack_name}, Switch {switch_num}")
                    log_error(error_logger, "duplicate_error", "Duplicate record found", {
                        "floor": floor,
                        "corridor": corridor,
                        "dc_number": dc_number,
                        "rack_name": rack_name,
                        "switch_number": switch_num
                    })
                    continue
                
                # Insert new record
                cursor.execute(
                    """
                    INSERT INTO datacenters (dc_number, floor, corridor, rack_name, switch_number)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (dc_number, floor, corridor, rack_name, str(switch_num))
                )
                inserted_count += 1
                
                # Log database operation
                log_database_operation(db_logger, "insert_datacenter", "Datacenter record inserted successfully", {
                    "floor": floor,
                    "corridor": corridor,
                    "dc_number": dc_number,
                    "rack_name": rack_name,
                    "switch_number": switch_num
                })
            
            self.conn.commit()
            
            if inserted_count > 0:
                success_msg = f"{inserted_count} رکورد با موفقیت ثبت شد" if self.language == "fa" else f"Successfully inserted {inserted_count} record(s)"
                self.show_toast(success_msg, "#4CAF50")
                
                # Clear form and reload data
                self.clear_form()
                self.load_data()
                
                dc_logger.info(f"Successfully inserted {inserted_count} datacenter records")
            else:
                warning_msg = "هیچ رکوردی ثبت نشد (همه تکراری بودند)" if self.language == "fa" else "No records were inserted (all were duplicates)"
                self.show_toast(warning_msg, "#FF9800")
                dc_logger.warning("No records inserted - all were duplicates")
            
        except sqlite3.Error as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "database_error",
                f"Database error in submit: {str(e)}",
                {
                    "module": __name__,
                    "function": current_func,
                    "error": str(e)
                }
            )
            dc_logger.error(f"Database error in submit: {str(e)}")
            self.show_toast(f"خطای دیتابیس: {str(e)}" if self.language == "fa" else f"Database error: {str(e)}", "#F44336")
        except ValueError as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "validation_error",
                f"Value error in submit: {str(e)}",
                {
                    "module": __name__,
                    "function": current_func,
                    "error": str(e)
                }
            )
            dc_logger.error(f"Value error in submit: {str(e)}")
            self.show_toast(f"ورودی نامعتبر: {str(e)}" if self.language == "fa" else f"Invalid input: {str(e)}", "#F44336")
        except Exception as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "unexpected_error",
                f"Unexpected error in submit: {str(e)}",
                {
                    "module": __name__,
                    "function": current_func,
                    # اینجا context متناسب با هر تابع اضافه شود
                }
            )
            self.show_toast(f"خطای غیرمنتظره: {str(e)}" if self.language == "fa" else f"Unexpected error: {str(e)}", "#F44336")
