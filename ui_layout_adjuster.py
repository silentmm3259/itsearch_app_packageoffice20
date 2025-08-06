#!/usr/bin/env python3
"""
Interactive UI Layout Adjuster for Room Entry Form
Allows real-time adjustment of spacing, field sizes, and table dimensions
"""

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

class UILayoutAdjuster:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("تنظیم کننده چیدمان UI - Room Entry Form")
        self.root.geometry("1000x800")
        
        # Default settings
        self.settings = {
            "label_field_spacing": 1,  # px between labels and fields
            "field_width": 8,  # width of input fields
            "table_height": 12,  # number of rows in table
            "column_widths": {
                "ID": 35,
                "Floor": 50,
                "Corridor": 50,
                "Room Number": 60,
                "Data Center": 40,
                "Switch": 60,
                "Port": 40,
                "Patch Panel": 70,
                "Photo": 60
            },
            "text_color": "#1A1A1A",
            "font_size": 10,
            "strategic_spacing": {
                "Corridor": 3,
                "Data Center": 3,
                "Port": 3
            }
        }
        
        self.create_widgets()
        self.load_settings()
        
    def create_widgets(self):
        """Create the adjustment interface"""
        
        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill="both", expand=True)
        
        # Title
        title_label = ttk.Label(
            main_frame,
            text="تنظیم کننده چیدمان UI - Room Entry Form",
            font=("Segoe UI", 14, "bold")
        )
        title_label.pack(pady=(0, 20))
        
        # Create notebook for different sections
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill="both", expand=True)
        
        # Spacing tab
        spacing_frame = ttk.Frame(notebook)
        notebook.add(spacing_frame, text="فاصله‌ها")
        self.create_spacing_tab(spacing_frame)
        
        # Field sizes tab
        field_frame = ttk.Frame(notebook)
        notebook.add(field_frame, text="اندازه فیلدها")
        self.create_field_sizes_tab(field_frame)
        
        # Table tab
        table_frame = ttk.Frame(notebook)
        notebook.add(table_frame, text="جدول")
        self.create_table_tab(table_frame)
        
        # Colors tab
        colors_frame = ttk.Frame(notebook)
        notebook.add(colors_frame, text="رنگ‌ها")
        self.create_colors_tab(colors_frame)
        
        # Preview tab
        preview_frame = ttk.Frame(notebook)
        notebook.add(preview_frame, text="پیش‌نمایش")
        self.create_preview_tab(preview_frame)
        
        # Action buttons
        action_frame = ttk.Frame(main_frame)
        action_frame.pack(fill="x", pady=(20, 0))
        
        ttk.Button(
            action_frame,
            text="پیش‌نمایش تغییرات",
            command=self.preview_changes
        ).pack(side="left", padx=(0, 10))
        
        ttk.Button(
            action_frame,
            text="ذخیره تنظیمات",
            command=self.save_settings
        ).pack(side="left", padx=(0, 10))
        
        ttk.Button(
            action_frame,
            text="اعمال در کد",
            command=self.apply_to_code
        ).pack(side="left", padx=(0, 10))
        
        ttk.Button(
            action_frame,
            text="بازنشانی",
            command=self.reset_settings
        ).pack(side="left")
        
    def create_spacing_tab(self, parent):
        """Create spacing adjustment controls"""
        
        # Label-field spacing
        spacing_frame = ttk.LabelFrame(parent, text="فاصله بین برچسب و فیلد", padding="10")
        spacing_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(spacing_frame, text="فاصله (پیکسل):").pack(side="left")
        
        self.spacing_var = tk.IntVar(value=self.settings["label_field_spacing"])
        spacing_scale = ttk.Scale(
            spacing_frame,
            from_=0,
            to=10,
            variable=self.spacing_var,
            orient="horizontal",
            length=200
        )
        spacing_scale.pack(side="left", padx=(10, 0))
        
        self.spacing_label = ttk.Label(spacing_frame, text=f"{self.spacing_var.get()}px")
        self.spacing_label.pack(side="left", padx=(10, 0))
        
        spacing_scale.configure(command=self.update_spacing_label)
        
        # Strategic spacing
        strategic_frame = ttk.LabelFrame(parent, text="فاصله استراتژیک (2 فاصله جلوتر)", padding="10")
        strategic_frame.pack(fill="x", padx=10, pady=5)
        
        self.strategic_vars = {}
        for field in ["Corridor", "Data Center", "Port"]:
            frame = ttk.Frame(strategic_frame)
            frame.pack(fill="x", pady=2)
            
            ttk.Label(frame, text=f"{field}:").pack(side="left")
            
            var = tk.IntVar(value=self.settings["strategic_spacing"].get(field, 3))
            self.strategic_vars[field] = var
            
            scale = ttk.Scale(
                frame,
                from_=0,
                to=10,
                variable=var,
                orient="horizontal",
                length=150
            )
            scale.pack(side="left", padx=(10, 0))
            
            label = ttk.Label(frame, text=f"{var.get()}px")
            label.pack(side="left", padx=(10, 0))
            
            scale.configure(command=lambda v, l=label: l.configure(text=f"{int(float(v))}px"))
        
    def create_field_sizes_tab(self, parent):
        """Create field size adjustment controls"""
        
        # Field width
        width_frame = ttk.LabelFrame(parent, text="عرض فیلدهای ورودی", padding="10")
        width_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(width_frame, text="عرض (کاراکتر):").pack(side="left")
        
        self.field_width_var = tk.IntVar(value=self.settings["field_width"])
        width_scale = ttk.Scale(
            width_frame,
            from_=5,
            to=15,
            variable=self.field_width_var,
            orient="horizontal",
            length=200
        )
        width_scale.pack(side="left", padx=(10, 0))
        
        self.width_label = ttk.Label(width_frame, text=f"{self.field_width_var.get()} chars")
        self.width_label.pack(side="left", padx=(10, 0))
        
        width_scale.configure(command=self.update_width_label)
        
        # Font size
        font_frame = ttk.LabelFrame(parent, text="اندازه فونت", padding="10")
        font_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(font_frame, text="اندازه (pt):").pack(side="left")
        
        self.font_size_var = tk.IntVar(value=self.settings["font_size"])
        font_scale = ttk.Scale(
            font_frame,
            from_=8,
            to=14,
            variable=self.font_size_var,
            orient="horizontal",
            length=200
        )
        font_scale.pack(side="left", padx=(10, 0))
        
        self.font_label = ttk.Label(font_frame, text=f"{self.font_size_var.get()}pt")
        self.font_label.pack(side="left", padx=(10, 0))
        
        font_scale.configure(command=self.update_font_label)
        
    def create_table_tab(self, parent):
        """Create table adjustment controls"""
        
        # Table height
        height_frame = ttk.LabelFrame(parent, text="ارتفاع جدول", padding="10")
        height_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(height_frame, text="تعداد ردیف‌ها:").pack(side="left")
        
        self.table_height_var = tk.IntVar(value=self.settings["table_height"])
        height_scale = ttk.Scale(
            height_frame,
            from_=8,
            to=20,
            variable=self.table_height_var,
            orient="horizontal",
            length=200
        )
        height_scale.pack(side="left", padx=(10, 0))
        
        self.height_label = ttk.Label(height_frame, text=f"{self.table_height_var.get()} rows")
        self.height_label.pack(side="left", padx=(10, 0))
        
        height_scale.configure(command=self.update_height_label)
        
        # Column widths
        column_frame = ttk.LabelFrame(parent, text="عرض ستون‌ها", padding="10")
        column_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Create scrollable frame for column controls
        canvas = tk.Canvas(column_frame)
        scrollbar = ttk.Scrollbar(column_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        self.column_vars = {}
        for i, (col_name, width) in enumerate(self.settings["column_widths"].items()):
            frame = ttk.Frame(scrollable_frame)
            frame.pack(fill="x", pady=2)
            
            ttk.Label(frame, text=f"{col_name}:").pack(side="left")
            
            var = tk.IntVar(value=width)
            self.column_vars[col_name] = var
            
            scale = ttk.Scale(
                frame,
                from_=20,
                to=100,
                variable=var,
                orient="horizontal",
                length=150
            )
            scale.pack(side="left", padx=(10, 0))
            
            label = ttk.Label(frame, text=f"{var.get()}px")
            label.pack(side="left", padx=(10, 0))
            
            scale.configure(command=lambda v, l=label: l.configure(text=f"{int(float(v))}px"))
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
    def create_colors_tab(self, parent):
        """Create color adjustment controls"""
        
        # Text color
        color_frame = ttk.LabelFrame(parent, text="رنگ متن", padding="10")
        color_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(color_frame, text="رنگ:").pack(side="left")
        
        self.text_color_var = tk.StringVar(value=self.settings["text_color"])
        color_entry = ttk.Entry(color_frame, textvariable=self.text_color_var, width=10)
        color_entry.pack(side="left", padx=(10, 0))
        
        # Color preview
        self.color_preview = tk.Label(color_frame, text="نمونه", bg=self.text_color_var.get(), fg="white")
        self.color_preview.pack(side="left", padx=(10, 0))
        
        color_entry.bind("<KeyRelease>", self.update_color_preview)
        
        # Preset colors
        preset_frame = ttk.LabelFrame(parent, text="رنگ‌های پیش‌فرض", padding="10")
        preset_frame.pack(fill="x", padx=10, pady=5)
        
        colors = [
            ("سیاه", "#000000"),
            ("خاکستری تیره", "#1A1A1A"),
            ("خاکستری متوسط", "#34495E"),
            ("آبی تیره", "#2C3E50"),
            ("سبز تیره", "#27AE60")
        ]
        
        for name, color in colors:
            btn = ttk.Button(
                preset_frame,
                text=name,
                command=lambda c=color: self.set_color(c)
            )
            btn.pack(side="left", padx=(0, 5))
        
    def create_preview_tab(self, parent):
        """Create preview area"""
        
        self.preview_text = tk.Text(parent, height=20, width=80)
        self.preview_text.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(parent, orient="vertical", command=self.preview_text.yview)
        scrollbar.pack(side="right", fill="y")
        self.preview_text.configure(yscrollcommand=scrollbar.set)
        
    def update_spacing_label(self, value):
        """Update spacing label"""
        self.spacing_label.configure(text=f"{int(float(value))}px")
        
    def update_width_label(self, value):
        """Update width label"""
        self.width_label.configure(text=f"{int(float(value))} chars")
        
    def update_font_label(self, value):
        """Update font label"""
        self.font_label.configure(text=f"{int(float(value))}pt")
        
    def update_height_label(self, value):
        """Update height label"""
        self.height_label.configure(text=f"{int(float(value))} rows")
        
    def update_color_preview(self, event=None):
        """Update color preview"""
        try:
            self.color_preview.configure(bg=self.text_color_var.get())
        except:
            pass
        
    def set_color(self, color):
        """Set color from preset"""
        self.text_color_var.set(color)
        self.update_color_preview()
        
    def get_current_settings(self):
        """Get current settings from UI"""
        settings = {
            "label_field_spacing": self.spacing_var.get(),
            "field_width": self.field_width_var.get(),
            "table_height": self.table_height_var.get(),
            "column_widths": {name: var.get() for name, var in self.column_vars.items()},
            "text_color": self.text_color_var.get(),
            "font_size": self.font_size_var.get(),
            "strategic_spacing": {name: var.get() for name, var in self.strategic_vars.items()}
        }
        return settings
        
    def preview_changes(self):
        """Preview the changes"""
        settings = self.get_current_settings()
        
        preview = f"""تنظیمات فعلی:

فاصله بین برچسب و فیلد: {settings['label_field_spacing']}px
عرض فیلدها: {settings['field_width']} کاراکتر
ارتفاع جدول: {settings['table_height']} ردیف
اندازه فونت: {settings['font_size']}pt
رنگ متن: {settings['text_color']}

فاصله استراتژیک:
"""
        
        for field, spacing in settings['strategic_spacing'].items():
            preview += f"  {field}: {spacing}px\n"
            
        preview += "\nعرض ستون‌ها:\n"
        for col, width in settings['column_widths'].items():
            preview += f"  {col}: {width}px\n"
            
        self.preview_text.delete(1.0, tk.END)
        self.preview_text.insert(1.0, preview)
        
    def save_settings(self):
        """Save settings to file"""
        settings = self.get_current_settings()
        
        try:
            with open("ui_settings.json", "w", encoding="utf-8") as f:
                json.dump(settings, f, indent=2, ensure_ascii=False)
            
            messagebox.showinfo("موفق", "تنظیمات با موفقیت ذخیره شد!")
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در ذخیره تنظیمات: {str(e)}")
            
    def load_settings(self):
        """Load settings from file"""
        try:
            if os.path.exists("ui_settings.json"):
                with open("ui_settings.json", "r", encoding="utf-8") as f:
                    saved_settings = json.load(f)
                    
                # Update UI with saved settings
                self.spacing_var.set(saved_settings.get("label_field_spacing", 1))
                self.field_width_var.set(saved_settings.get("field_width", 8))
                self.table_height_var.set(saved_settings.get("table_height", 12))
                self.text_color_var.set(saved_settings.get("text_color", "#1A1A1A"))
                self.font_size_var.set(saved_settings.get("font_size", 10))
                
                # Update column widths
                for col, width in saved_settings.get("column_widths", {}).items():
                    if col in self.column_vars:
                        self.column_vars[col].set(width)
                        
                # Update strategic spacing
                for field, spacing in saved_settings.get("strategic_spacing", {}).items():
                    if field in self.strategic_vars:
                        self.strategic_vars[field].set(spacing)
                        
        except Exception as e:
            print(f"خطا در بارگذاری تنظیمات: {str(e)}")
            
    def reset_settings(self):
        """Reset to default settings"""
        self.spacing_var.set(1)
        self.field_width_var.set(8)
        self.table_height_var.set(12)
        self.text_color_var.set("#1A1A1A")
        self.font_size_var.set(10)
        
        # Reset column widths
        for col, width in self.settings["column_widths"].items():
            if col in self.column_vars:
                self.column_vars[col].set(width)
                
        # Reset strategic spacing
        for field, spacing in self.settings["strategic_spacing"].items():
            if field in self.strategic_vars:
                self.strategic_vars[field].set(spacing)
                
        messagebox.showinfo("بازنشانی", "تنظیمات به حالت پیش‌فرض بازگردانده شد!")
        
    def apply_to_code(self):
        """Apply settings to room_entry.py code"""
        settings = self.get_current_settings()
        
        try:
            # Read current room_entry.py
            with open("room_entry.py", "r", encoding="utf-8") as f:
                content = f.read()
            
            # Apply spacing changes
            content = self.apply_spacing_changes(content, settings)
            
            # Apply field width changes
            content = self.apply_field_width_changes(content, settings)
            
            # Apply table changes
            content = self.apply_table_changes(content, settings)
            
            # Apply color changes
            content = self.apply_color_changes(content, settings)
            
            # Write back to file
            with open("room_entry.py", "w", encoding="utf-8") as f:
                f.write(content)
                
            messagebox.showinfo("موفق", "تغییرات با موفقیت در کد اعمال شد!")
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در اعمال تغییرات: {str(e)}")
            
    def apply_spacing_changes(self, content, settings):
        """Apply spacing changes to code"""
        # Replace label-field spacing
        old_spacing = 'padx=1, pady=2'
        new_spacing = f'padx={settings["label_field_spacing"]}, pady=2'
        content = content.replace(old_spacing, new_spacing)
        
        # Apply strategic spacing
        for field, spacing in settings["strategic_spacing"].items():
            if field == "Corridor":
                old_strategic = 'padx=3, pady=2, sticky="w")  # 2 spaces forward (3px instead of 1px)'
                new_strategic = f'padx={spacing}, pady=2, sticky="w")  # Strategic spacing'
                content = content.replace(old_strategic, new_strategic)
            elif field == "Data Center":
                # Find and replace Data Center label spacing
                pattern = 'text="🏢 Data Center:",\n                font=("Segoe UI", 10, "bold"),\n                foreground="#1A1A1A",  # Darker, clearer text color\n                anchor="w"\n            ).grid(row=1, column=2, padx=3, pady=2, sticky="w")  # 2 spaces forward (3px instead of 1px)'
                replacement = f'text="🏢 Data Center:",\n                font=("Segoe UI", 10, "bold"),\n                foreground="#1A1A1A",  # Darker, clearer text color\n                anchor="w"\n            ).grid(row=1, column=2, padx={spacing}, pady=2, sticky="w")  # Strategic spacing'
                content = content.replace(pattern, replacement)
            elif field == "Port":
                # Find and replace Port label spacing
                pattern = 'text="🔌 Port:",\n                font=("Segoe UI", 10, "bold"),\n                foreground="#1A1A1A",  # Darker, clearer text color\n                anchor="w"\n            ).grid(row=2, column=2, padx=3, pady=2, sticky="w")  # 2 spaces forward (3px instead of 1px)'
                replacement = f'text="🔌 Port:",\n                font=("Segoe UI", 10, "bold"),\n                foreground="#1A1A1A",  # Darker, clearer text color\n                anchor="w"\n            ).grid(row=2, column=2, padx={spacing}, pady=2, sticky="w")  # Strategic spacing'
                content = content.replace(pattern, replacement)
        
        return content
        
    def apply_field_width_changes(self, content, settings):
        """Apply field width changes to code"""
        # Replace field widths
        old_width = 'width=8'
        new_width = f'width={settings["field_width"]}'
        content = content.replace(old_width, new_width)
        
        # Replace font size
        old_font = 'font=("Segoe UI", 10, "bold")'
        new_font = f'font=("Segoe UI", {settings["font_size"]}, "bold")'
        content = content.replace(old_font, new_font)
        
        return content
        
    def apply_table_changes(self, content, settings):
        """Apply table changes to code"""
        # Replace table height
        old_height = 'height=12'
        new_height = f'height={settings["table_height"]}'
        content = content.replace(old_height, new_height)
        
        # Replace column widths
        for col, width in settings["column_widths"].items():
            old_col = f'("{col}", {width})'
            new_col = f'("{col}", {width})'
            # This is a simple replacement - in practice you'd need more sophisticated parsing
            content = content.replace(old_col, new_col)
        
        return content
        
    def apply_color_changes(self, content, settings):
        """Apply color changes to code"""
        # Replace text color
        old_color = 'foreground="#1A1A1A"'
        new_color = f'foreground="{settings["text_color"]}"'
        content = content.replace(old_color, new_color)
        
        return content
        
    def run(self):
        """Run the adjuster"""
        self.root.mainloop()

if __name__ == "__main__":
    adjuster = UILayoutAdjuster()
    adjuster.run() 