#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Error Log Viewer - نمایشگر لاگ‌های خطا

ابزار گرافیکی برای مشاهده و تحلیل لاگ‌های خطا و پیام‌های سیستم
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
from datetime import datetime, timedelta
from pathlib import Path
import threading
from typing import Dict, List, Any
import webbrowser
import os

try:
    from error_logger import error_logger, ErrorSeverity, MessageType
    ERROR_LOGGING_AVAILABLE = True
except ImportError:
    ERROR_LOGGING_AVAILABLE = False

class ErrorLogViewer:
    """نمایشگر لاگ‌های خطا"""
    
    def __init__(self, parent=None):
        self.parent = parent
        self.window = None
        self.tree = None
        self.detail_text = None
        self.filter_vars = {}
        self.current_logs = []
        
        # رنگ‌ها برای انواع مختلف پیام
        self.severity_colors = {
            "critical": "#FF0000",  # قرمز
            "high": "#FF6600",      # نارنجی
            "medium": "#FFAA00",    # زرد
            "low": "#00AA00",       # سبز
            "info": "#0066CC"       # آبی
        }
        
        self.message_type_colors = {
            "error": "#FF4444",
            "warning": "#FF8800", 
            "info": "#4488FF",
            "success": "#44AA44",
            "user_action": "#8844FF",
            "system_event": "#44AAAA"
        }
    
    def show(self):
        """نمایش پنجره نمایشگر لاگ"""
        if self.window and self.window.winfo_exists():
            self.window.lift()
            return
            
        self.create_window()
        self.load_logs()
    
    def create_window(self):
        """ایجاد پنجره اصلی"""
        self.window = tk.Toplevel(self.parent) if self.parent else tk.Tk()
        self.window.title("نمایشگر لاگ‌های خطا و پیام‌ها")
        self.window.geometry("1200x800")
        self.window.configure(bg='#f0f0f0')
        
        # تنظیم آیکون
        try:
            self.window.iconbitmap("icon.ico")
        except:
            pass
        
        self.create_widgets()
        self.setup_layout()
        
        # بارگذاری اولیه
        self.refresh_logs()
    
    def create_widgets(self):
        """ایجاد ویجت‌ها"""
        
        # نوار ابزار
        toolbar_frame = ttk.Frame(self.window)
        
        # دکمه‌های کنترل
        ttk.Button(toolbar_frame, text="🔄 بروزرسانی", command=self.refresh_logs).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar_frame, text="🗑️ پاک کردن", command=self.clear_logs).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar_frame, text="💾 ذخیره گزارش", command=self.export_report).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar_frame, text="📊 آمار", command=self.show_statistics).pack(side=tk.LEFT, padx=2)
        
        ttk.Separator(toolbar_frame, orient='vertical').pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # فیلترها
        ttk.Label(toolbar_frame, text="فیلتر:").pack(side=tk.LEFT, padx=2)
        
        # فیلتر شدت
        ttk.Label(toolbar_frame, text="شدت:").pack(side=tk.LEFT, padx=2)
        self.severity_filter = ttk.Combobox(toolbar_frame, width=10, values=["همه", "critical", "high", "medium", "low", "info"])
        self.severity_filter.set("همه")
        self.severity_filter.bind('<<ComboboxSelected>>', self.apply_filters)
        self.severity_filter.pack(side=tk.LEFT, padx=2)
        
        # فیلتر نوع پیام
        ttk.Label(toolbar_frame, text="نوع:").pack(side=tk.LEFT, padx=2)
        self.type_filter = ttk.Combobox(toolbar_frame, width=12, values=["همه", "error", "warning", "info", "success", "user_action", "system_event"])
        self.type_filter.set("همه")
        self.type_filter.bind('<<ComboboxSelected>>', self.apply_filters)
        self.type_filter.pack(side=tk.LEFT, padx=2)
        
        # فیلتر کامپوننت
        ttk.Label(toolbar_frame, text="کامپوننت:").pack(side=tk.LEFT, padx=2)
        self.component_filter = ttk.Combobox(toolbar_frame, width=10)
        self.component_filter.bind('<<ComboboxSelected>>', self.apply_filters)
        self.component_filter.pack(side=tk.LEFT, padx=2)
        
        # جستجو
        ttk.Label(toolbar_frame, text="جستجو:").pack(side=tk.LEFT, padx=2)
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.on_search_change)
        search_entry = ttk.Entry(toolbar_frame, textvariable=self.search_var, width=20)
        search_entry.pack(side=tk.LEFT, padx=2)
        
        # فریم اصلی
        main_frame = ttk.PanedWindow(self.window, orient=tk.VERTICAL)
        
        # فریم لیست لاگ‌ها
        log_frame = ttk.Frame(main_frame)
        
        # Treeview برای نمایش لاگ‌ها
        columns = ("زمان", "نوع", "شدت", "عنوان", "کامپوننت", "کاربر")
        self.tree = ttk.Treeview(log_frame, columns=columns, show='headings', height=15)
        
        # تنظیم ستون‌ها
        self.tree.heading("زمان", text="زمان")
        self.tree.heading("نوع", text="نوع")
        self.tree.heading("شدت", text="شدت")
        self.tree.heading("عنوان", text="عنوان")
        self.tree.heading("کامپوننت", text="کامپوننت")
        self.tree.heading("کاربر", text="کاربر")
        
        self.tree.column("زمان", width=150)
        self.tree.column("نوع", width=100)
        self.tree.column("شدت", width=80)
        self.tree.column("عنوان", width=300)
        self.tree.column("کامپوننت", width=100)
        self.tree.column("کاربر", width=100)
        
        # Scrollbar برای Treeview
        tree_scroll = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=tree_scroll.set)
        
        # بایند کردن انتخاب
        self.tree.bind('<<TreeviewSelect>>', self.on_log_select)
        
        # فریم جزئیات
        detail_frame = ttk.LabelFrame(main_frame, text="جزئیات لاگ")
        
        # متن جزئیات
        self.detail_text = tk.Text(detail_frame, height=10, wrap=tk.WORD, font=('Consolas', 10))
        detail_scroll = ttk.Scrollbar(detail_frame, orient=tk.VERTICAL, command=self.detail_text.yview)
        self.detail_text.configure(yscrollcommand=detail_scroll.set)
        
        # ذخیره ویجت‌ها
        self.toolbar_frame = toolbar_frame
        self.main_frame = main_frame
        self.log_frame = log_frame
        self.detail_frame = detail_frame
        self.tree_scroll = tree_scroll
        self.detail_scroll = detail_scroll
    
    def setup_layout(self):
        """تنظیم چیدمان"""
        # نوار ابزار
        self.toolbar_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # فریم اصلی
        self.main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # فریم لیست لاگ‌ها
        self.log_frame.pack(fill=tk.BOTH, expand=True)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # فریم جزئیات
        self.detail_frame.pack(fill=tk.BOTH, expand=True)
        self.detail_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.detail_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        # اضافه کردن فریم‌ها به PanedWindow
        self.main_frame.add(self.log_frame, weight=2)
        self.main_frame.add(self.detail_frame, weight=1)
    
    def load_logs(self):
        """بارگذاری لاگ‌ها"""
        if not ERROR_LOGGING_AVAILABLE:
            messagebox.showerror("خطا", "سیستم error logging در دسترس نیست")
            return
        
        try:
            # دریافت لاگ‌های اخیر
            self.current_logs = error_logger.get_recent_errors(1000)
            
            # به‌روزرسانی فیلتر کامپوننت
            components = set()
            for log in self.current_logs:
                if log.get('component'):
                    components.add(log['component'])
            
            self.component_filter['values'] = ["همه"] + sorted(list(components))
            if not self.component_filter.get():
                self.component_filter.set("همه")
            
            # نمایش لاگ‌ها
            self.display_logs(self.current_logs)
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در بارگذاری لاگ‌ها: {str(e)}")
    
    def display_logs(self, logs: List[Dict]):
        """نمایش لاگ‌ها در Treeview"""
        # پاک کردن موارد قبلی
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # اضافه کردن لاگ‌های جدید
        for log in reversed(logs):  # جدیدترین‌ها اول
            timestamp = log.get('timestamp', '')
            if timestamp:
                try:
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    formatted_time = dt.strftime('%Y-%m-%d %H:%M:%S')
                except:
                    formatted_time = timestamp[:19]  # فقط قسمت تاریخ و زمان
            else:
                formatted_time = ''
            
            message_type = log.get('message_type', '')
            severity = log.get('severity', '')
            title = log.get('title', '')
            component = log.get('component', '')
            user = log.get('user', '') or ''
            
            # اضافه کردن به tree
            item = self.tree.insert('', 'end', values=(
                formatted_time,
                message_type,
                severity,
                title,
                component,
                user
            ))
            
            # رنگ‌آمیزی بر اساس شدت
            if severity in self.severity_colors:
                self.tree.set(item, "شدت", severity)
                # تنظیم رنگ پس‌زمینه
                try:
                    self.tree.item(item, tags=(severity,))
                except:
                    pass
        
        # تنظیم رنگ‌ها
        for severity, color in self.severity_colors.items():
            try:
                self.tree.tag_configure(severity, background=color, foreground='white')
            except:
                pass
    
    def on_log_select(self, event):
        """هنگام انتخاب لاگ"""
        selection = self.tree.selection()
        if not selection:
            return
        
        item = self.tree.item(selection[0])
        values = item['values']
        
        if not values:
            return
        
        # پیدا کردن لاگ مربوطه
        timestamp = values[0]
        title = values[3]
        
        selected_log = None
        for log in self.current_logs:
            log_time = log.get('timestamp', '')
            if log_time:
                try:
                    dt = datetime.fromisoformat(log_time.replace('Z', '+00:00'))
                    formatted_time = dt.strftime('%Y-%m-%d %H:%M:%S')
                except:
                    formatted_time = log_time[:19]
            else:
                formatted_time = ''
            
            if formatted_time == timestamp and log.get('title') == title:
                selected_log = log
                break
        
        if selected_log:
            self.show_log_details(selected_log)
    
    def show_log_details(self, log: Dict):
        """نمایش جزئیات لاگ"""
        self.detail_text.delete(1.0, tk.END)
        
        details = []
        details.append(f"زمان: {log.get('timestamp', 'نامشخص')}")
        details.append(f"نوع پیام: {log.get('message_type', 'نامشخص')}")
        details.append(f"شدت: {log.get('severity', 'نامشخص')}")
        details.append(f"عنوان: {log.get('title', 'نامشخص')}")
        details.append(f"پیام: {log.get('message', 'نامشخص')}")
        details.append(f"کامپوننت: {log.get('component', 'نامشخص')}")
        details.append(f"کاربر: {log.get('user', 'نامشخص')}")
        
        if log.get('function_name'):
            details.append(f"تابع: {log['function_name']}")
        if log.get('file_name'):
            details.append(f"فایل: {log['file_name']}")
        if log.get('line_number'):
            details.append(f"خط: {log['line_number']}")
        if log.get('user_action'):
            details.append(f"عمل کاربر: {log['user_action']}")
        if log.get('error_code'):
            details.append(f"کد خطا: {log['error_code']}")
        
        details.append("\n" + "="*50)
        
        if log.get('context'):
            details.append("اطلاعات اضافی:")
            context = log['context']
            if isinstance(context, dict):
                for key, value in context.items():
                    details.append(f"  {key}: {value}")
            else:
                details.append(f"  {context}")
            details.append("")
        
        if log.get('stack_trace'):
            details.append("Stack Trace:")
            details.append(log['stack_trace'])
        
        self.detail_text.insert(tk.END, "\n".join(details))
    
    def apply_filters(self, event=None):
        """اعمال فیلترها"""
        if not self.current_logs:
            return
        
        filtered_logs = []
        
        severity_filter = self.severity_filter.get()
        type_filter = self.type_filter.get()
        component_filter = self.component_filter.get()
        search_text = self.search_var.get().lower()
        
        for log in self.current_logs:
            # فیلتر شدت
            if severity_filter != "همه" and log.get('severity') != severity_filter:
                continue
            
            # فیلتر نوع
            if type_filter != "همه" and log.get('message_type') != type_filter:
                continue
            
            # فیلتر کامپوننت
            if component_filter != "همه" and log.get('component') != component_filter:
                continue
            
            # فیلتر جستجو
            if search_text:
                searchable_text = f"{log.get('title', '')} {log.get('message', '')} {log.get('component', '')}".lower()
                if search_text not in searchable_text:
                    continue
            
            filtered_logs.append(log)
        
        self.display_logs(filtered_logs)
    
    def on_search_change(self, *args):
        """هنگام تغییر متن جستجو"""
        # تاخیر کوتاه برای جلوگیری از جستجوی مکرر
        if hasattr(self, '_search_timer'):
            self.window.after_cancel(self._search_timer)
        
        self._search_timer = self.window.after(300, self.apply_filters)
    
    def refresh_logs(self):
        """بروزرسانی لاگ‌ها"""
        self.load_logs()
    
    def clear_logs(self):
        """پاک کردن لاگ‌ها"""
        if messagebox.askyesno("تایید", "آیا مطمئن هستید که می‌خواهید تمام لاگ‌ها را پاک کنید؟"):
            try:
                # پاک کردن لاگ‌های حافظه
                if ERROR_LOGGING_AVAILABLE:
                    error_logger.recent_errors.clear()
                    error_logger.error_counts = {
                        "total": 0,
                        "critical": 0,
                        "high": 0,
                        "medium": 0,
                        "low": 0
                    }
                
                # پاک کردن نمایش
                self.current_logs = []
                self.display_logs([])
                self.detail_text.delete(1.0, tk.END)
                
                messagebox.showinfo("موفقیت", "لاگ‌ها با موفقیت پاک شدند")
                
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در پاک کردن لاگ‌ها: {str(e)}")
    
    def export_report(self):
        """صادر کردن گزارش"""
        try:
            filename = filedialog.asksaveasfilename(
                title="ذخیره گزارش",
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("JSON files", "*.json"), ("All files", "*.*")]
            )
            
            if not filename:
                return
            
            if ERROR_LOGGING_AVAILABLE:
                if filename.endswith('.json'):
                    # صادر کردن به صورت JSON
                    with open(filename, 'w', encoding='utf-8') as f:
                        json.dump(self.current_logs, f, ensure_ascii=False, indent=2)
                else:
                    # صادر کردن گزارش متنی
                    report_file = error_logger.generate_error_report(filename)
                
                messagebox.showinfo("موفقیت", f"گزارش در {filename} ذخیره شد")
            else:
                messagebox.showerror("خطا", "سیستم error logging در دسترس نیست")
                
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در صادر کردن گزارش: {str(e)}")
    
    def show_statistics(self):
        """نمایش آمار لاگ‌ها"""
        if not ERROR_LOGGING_AVAILABLE:
            messagebox.showerror("خطا", "سیستم error logging در دسترس نیست")
            return
        
        try:
            summary = error_logger.get_error_summary()
            
            stats_text = f"""آمار لاگ‌های سیستم
{"="*30}

تعداد کل خطاها: {summary['total_errors']}
خطاهای بحرانی: {summary['critical_errors']}
خطاهای مهم: {summary['high_priority_errors']}
خطاهای متوسط: {summary['medium_priority_errors']}
خطاهای کم اهمیت: {summary['low_priority_errors']}

تعداد لاگ‌های اخیر: {summary['recent_errors_count']}
آخرین خطا: {summary['last_error_time'] or 'هیچ'}

تحلیل بر اساس نوع پیام:
"""
            
            # تحلیل بر اساس نوع پیام
            type_counts = {}
            component_counts = {}
            
            for log in self.current_logs:
                msg_type = log.get('message_type', 'unknown')
                component = log.get('component', 'unknown')
                
                type_counts[msg_type] = type_counts.get(msg_type, 0) + 1
                component_counts[component] = component_counts.get(component, 0) + 1
            
            for msg_type, count in sorted(type_counts.items()):
                stats_text += f"  {msg_type}: {count}\n"
            
            stats_text += f"\nتحلیل بر اساس کامپوننت:\n"
            for component, count in sorted(component_counts.items()):
                stats_text += f"  {component}: {count}\n"
            
            # نمایش در پنجره جداگانه
            stats_window = tk.Toplevel(self.window)
            stats_window.title("آمار لاگ‌ها")
            stats_window.geometry("400x500")
            
            text_widget = tk.Text(stats_window, wrap=tk.WORD, font=('Consolas', 10))
            scrollbar = ttk.Scrollbar(stats_window, orient=tk.VERTICAL, command=text_widget.yview)
            text_widget.configure(yscrollcommand=scrollbar.set)
            
            text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
            scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
            
            text_widget.insert(tk.END, stats_text)
            text_widget.configure(state='disabled')
            
        except Exception as e:
            messagebox.showerror("خطا", f"خطا در تولید آمار: {str(e)}")

def show_error_log_viewer(parent=None):
    """نمایش نمایشگر لاگ خطا"""
    viewer = ErrorLogViewer(parent)
    viewer.show()
    return viewer

if __name__ == "__main__":
    # تست مستقل
    viewer = ErrorLogViewer()
    viewer.show()
    viewer.window.mainloop()
