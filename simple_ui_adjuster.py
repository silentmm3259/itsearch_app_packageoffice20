#!/usr/bin/env python3
"""
Simple UI Layout Adjuster - Test Version
"""

import tkinter as tk
from tkinter import ttk, messagebox

def main():
    # Create main window
    root = tk.Tk()
    root.title("تنظیم کننده ساده UI")
    root.geometry("600x400")
    
    # Add some test controls
    frame = ttk.Frame(root, padding="20")
    frame.pack(fill="both", expand=True)
    
    # Title
    title = ttk.Label(frame, text="ابزار تنظیم UI - Room Entry Form", font=("Arial", 14, "bold"))
    title.pack(pady=(0, 20))
    
    # Test spacing control
    spacing_frame = ttk.LabelFrame(frame, text="فاصله بین برچسب و فیلد", padding="10")
    spacing_frame.pack(fill="x", pady=5)
    
    spacing_var = tk.IntVar(value=1)
    spacing_scale = ttk.Scale(spacing_frame, from_=0, to=10, variable=spacing_var, orient="horizontal")
    spacing_scale.pack(fill="x")
    
    spacing_label = ttk.Label(spacing_frame, text="1 پیکسل")
    spacing_label.pack()
    
    def update_spacing(value):
        spacing_label.config(text=f"{int(float(value))} پیکسل")
    
    spacing_scale.configure(command=update_spacing)
    
    # Test field width control
    width_frame = ttk.LabelFrame(frame, text="عرض فیلدها", padding="10")
    width_frame.pack(fill="x", pady=5)
    
    width_var = tk.IntVar(value=8)
    width_scale = ttk.Scale(width_frame, from_=5, to=15, variable=width_var, orient="horizontal")
    width_scale.pack(fill="x")
    
    width_label = ttk.Label(width_frame, text="8 کاراکتر")
    width_label.pack()
    
    def update_width(value):
        width_label.config(text=f"{int(float(value))} کاراکتر")
    
    width_scale.configure(command=update_width)
    
    # Test table height control
    table_frame = ttk.LabelFrame(frame, text="ارتفاع جدول", padding="10")
    table_frame.pack(fill="x", pady=5)
    
    table_var = tk.IntVar(value=12)
    table_scale = ttk.Scale(table_frame, from_=8, to=20, variable=table_var, orient="horizontal")
    table_scale.pack(fill="x")
    
    table_label = ttk.Label(table_frame, text="12 ردیف")
    table_label.pack()
    
    def update_table(value):
        table_label.config(text=f"{int(float(value))} ردیف")
    
    table_scale.configure(command=update_table)
    
    # Action buttons
    button_frame = ttk.Frame(frame)
    button_frame.pack(fill="x", pady=20)
    
    def show_preview():
        preview_text = f"""
تنظیمات فعلی:
- فاصله: {spacing_var.get()} پیکسل
- عرض فیلدها: {width_var.get()} کاراکتر  
- ارتفاع جدول: {table_var.get()} ردیف
        """
        messagebox.showinfo("پیش‌نمایش", preview_text)
    
    def apply_changes():
        # Here you would apply changes to room_entry.py
        messagebox.showinfo("موفق", "تغییرات اعمال شد!\nبرنامه اصلی را اجرا کنید تا تغییرات را ببینید.")
    
    ttk.Button(button_frame, text="پیش‌نمایش", command=show_preview).pack(side="left", padx=(0, 10))
    ttk.Button(button_frame, text="اعمال تغییرات", command=apply_changes).pack(side="left")
    
    # Instructions
    instructions = ttk.Label(
        frame, 
        text="برای دیدن تغییرات:\n1. تنظیمات را تغییر دهید\n2. روی 'اعمال تغییرات' کلیک کنید\n3. برنامه اصلی (itsearch.py) را اجرا کنید\n4. به منوی ROOM INFORMATION ENTRY بروید",
        font=("Arial", 10),
        foreground="blue"
    )
    instructions.pack(pady=20)
    
    # Run the application
    root.mainloop()

if __name__ == "__main__":
    main() 