#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import re
import os
import logging
from datetime import datetime
import subprocess
import platform
from tkinter.filedialog import asksaveasfilename
from utils import setup_logging, log_error, log_user_action, log_database_operation
import traceback
import inspect

# Setup comprehensive logging
loggers = setup_logging()
ip_logger = logging.getLogger('ip_range_entry')
error_logger = logging.getLogger('errors')
user_logger = logging.getLogger('user_actions')
db_logger = logging.getLogger('database')

# Also keep basic logging for backward compatibility
logging.basicConfig(
    filename=os.path.join(os.path.dirname(os.path.abspath(__file__)), "LOG", "ip_range_entry.log"),
    level=logging.DEBUG,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

def ip_to_int(ip):
    """Convert IP address string to integer"""
    parts = ip.split('.')
    return (int(parts[0]) << 24) + (int(parts[1]) << 16) + (int(parts[2]) << 8) + int(parts[3])

def parse_range_prefix(prefix):
    """Parse IP range prefix and return start IP as integer"""
    return ip_to_int(prefix)

def ranges_overlap(start1, end1, start2, end2):
    """Check if two IP ranges overlap"""
    return start1 <= end2 and start2 <= end1

def is_ip_range_overlap(new_prefix, new_cidr, conn, exclude_id=None):
    """Check if new IP range overlaps with existing ranges"""
    try:
        new_start = parse_range_prefix(new_prefix)
        new_end = new_start + (2 ** (32 - new_cidr)) - 1
        
        cursor = conn.cursor()
        if exclude_id:
            cursor.execute(
                "SELECT id, range_prefix, cidr, hq_number, scope_number FROM ip_ranges WHERE id != ?",
                (exclude_id,)
            )
        else:
            cursor.execute("SELECT id, range_prefix, cidr, hq_number, scope_number FROM ip_ranges")
        
        overlapping_ranges = []
        for row in cursor.fetchall():
            record_id, existing_prefix, existing_cidr, hq_number, scope_number = row
            existing_start = parse_range_prefix(existing_prefix)
            existing_end = existing_start + (2 ** (32 - existing_cidr)) - 1
            
            if ranges_overlap(new_start, new_end, existing_start, existing_end):
                overlapping_ranges.append({
                    'id': record_id,
                    'prefix': existing_prefix,
                    'cidr': existing_cidr,
                    'hq_number': hq_number,
                    'scope_number': scope_number
                })
        
        if overlapping_ranges:
            # Log overlapping ranges for debugging
            overlap_info = []
            for overlap in overlapping_ranges:
                overlap_info.append(f"HQ:{overlap['hq_number']}, Scope:{overlap['scope_number']} ({overlap['prefix']}/{overlap['cidr']})")
            
            logging.warning(f"IP range overlap detected with: {', '.join(overlap_info)}")
            return True, overlapping_ranges
        
        return False, []
    except Exception as e:
        logging.error(f"Error checking IP range overlap: {e}")
        return True, []  # Assume overlap on error for safety

def get_safe_text(lang, key, default=""):
    """Get text safely with fallback"""
    try:
        if lang == "fa":
            texts = {
                "success": "موفقیت",
                "error": "خطا",
                "confirm": "تایید",
                "cancel": "انصراف"
            }
        else:
            texts = {
                "success": "Success",
                "error": "Error", 
                "confirm": "Confirm",
                "cancel": "Cancel"
            }
        return texts.get(key, default)
    except:
        return default

class IPRangeEntryForm(ttk.Frame):
    def __init__(self, parent, db_name, custom_font, title_font, language, conn, app=None):
        try:
            super().__init__(parent)
            self.db_name = db_name
            self.custom_font = custom_font or ("Arial", 12)
            self.title_font = title_font or ("Arial", 14, "bold")
            self.language = language or "en"
            self.conn = conn
            self.app = app  # Store app reference for toast notifications
            self.log_file = os.path.join(os.path.dirname(__file__), 'ip_range_entry.log')
            self.pack(fill="both", expand=True, padx=10, pady=10)
            # تغییر عنوان پنجره اصلی فقط اگر Tk یا Toplevel باشد
            if isinstance(self.master, (tk.Tk, tk.Toplevel)):
                self.master.title("مدیریت IPها" if self.language == "fa" else "IP Management")
            self._create_widgets()
            logging.info("IPRangeEntryForm initialized successfully")
            # Bind cleanup on destroy
            self.bind("<Destroy>", self._on_destroy)
        except Exception as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "unexpected_error",
                f"Unexpected error in {current_func}: {str(e)}",
                {
                    "module": __name__,
                    "function": current_func,
                    "traceback": traceback.format_exc()
                }
            )
            self.show_error("خطای غیرمنتظره رخ داد.")
            raise

    def _on_num_ips_change(self, event):
        """Calculate CIDR when number of IPs changes"""
        try:
            num_ips_text = self.num_ips_entry.get().strip()
            if num_ips_text and num_ips_text.isdigit():
                num_ips = int(num_ips_text)
                if num_ips > 0:
                    # Calculate CIDR: find the smallest CIDR that can accommodate num_ips
                    cidr = 32
                    for i in range(32, -1, -1):
                        if 2 ** (32 - i) >= num_ips:
                            cidr = i
                            break
                    
                    # Update CIDR field
                    self.cidr_entry.delete(0, "end")
                    self.cidr_entry.insert(0, str(cidr))
                    
                    # Log the calculation
                    with open(self.log_file, "a", encoding="utf-8") as f:
                        f.write(f"Calculated CIDR: {cidr} for {num_ips} IPs\n")
                    print(f"محاسبه شد: CIDR {cidr} برای {num_ips} IP")
                    
        except ValueError as e:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"ValueError in _on_num_ips_change: {str(e)}\n")
            print(f"خطا در محاسبه CIDR: {e}")
        except Exception as e:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"Error calculating CIDR: {str(e)}\n")
            print(f"خطا در محاسبه CIDR: {e}")

    def _on_cidr_change(self, event):
        """Calculate number of IPs when CIDR changes"""
        try:
            cidr_text = self.cidr_entry.get().strip()
            if cidr_text and cidr_text.isdigit():
                cidr = int(cidr_text)
                if 0 <= cidr <= 32:
                    num_ips = 2 ** (32 - cidr)
                    
                    # Update number of IPs field
                    self.num_ips_entry.delete(0, "end")
                    self.num_ips_entry.insert(0, str(num_ips))
                    
                    # Log the calculation
                    with open(self.log_file, "a", encoding="utf-8") as f:
                        f.write(f"Calculated number of IPs: {num_ips} for CIDR {cidr}\n")
                    print(f"محاسبه شد: {num_ips} IP برای CIDR {cidr}")
                    
        except ValueError as e:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"ValueError in _on_cidr_change: {str(e)}\n")
            print(f"خطا در محاسبه تعداد IP: {e}")
        except Exception as e:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"Error calculating number of IPs: {str(e)}\n")
            print(f"خطا در محاسبه تعداد IP: {e}")

    def _show_condition(self, field):
        """Show condition text for the specified field"""
        try:
            if self.language == "fa":
                conditions = {
                    "prefix": "فرمت: A.B.C.D (مثال: 192.168.1.0)",
                    "cidr": "عدد بین 0 تا 32 (مثال: 24)",
                    "num_ips": "توان ۲ (مثال: 32، 64، 128)",
                    "hq": "فقط عدد",
                    "scope": "فقط عدد",
                    "dept": "فقط حروف",
                }
            else:
                conditions = {
                    "prefix": "Format: A.B.C.D (e.g., 192.168.1.0)",
                    "cidr": "Number between 0 and 32 (e.g., 24)",
                    "num_ips": "Power of 2 (e.g., 32, 64, 128)",
                    "hq": "Numbers only",
                    "scope": "Numbers only",
                    "dept": "Letters only",
                }
            
            condition_text = conditions.get(field, "")
            if hasattr(self, 'condition_label') and self.condition_label.winfo_exists():
                self.condition_label.configure(text=condition_text)
                print(f"نمایش شرط برای {field}: {condition_text}")
            
            # Log the condition display
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"Showing condition for {field}: {condition_text}\n")
                
        except Exception as e:
            print(f"خطا در نمایش شرط برای {field}: {e}")
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"Error showing condition for {field}: {str(e)}\n")

    def _clear_condition(self):
        """Clear condition text"""
        try:
            if hasattr(self, 'condition_label') and self.condition_label.winfo_exists():
                self.condition_label.configure(text="")
                print("شرط پاک شد")
        except Exception as e:
            print(f"خطا در پاک کردن شرط: {e}")
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"Error clearing condition: {str(e)}\n")

    def clear_form(self):
        """Clear all form fields"""
        self.hq_number_entry.delete(0, "end")
        self.scope_number_entry.delete(0, "end")
        self.department_name_entry.delete(0, "end")
        if hasattr(self, 'range_prefix_entry') and self.range_prefix_entry:
            self.range_prefix_entry.delete(0, "end")
        self.num_ips_entry.delete(0, "end")
        self.cidr_entry.delete(0, "end")
        self._clear_condition()
        self.tree.selection_remove(self.tree.selection())
        self.submit_btn.config(text="ثبت" if self.language == "fa" else "Submit")

    def load_ranges(self):
        """Load IP ranges into the tree view with proper reserved count"""
        try:
            # Clear existing items
            for i in self.tree.get_children():
                self.tree.delete(i)
            
            cursor = self.conn.cursor()
            
            # Get all IP ranges with all columns
            cursor.execute(
                "SELECT id, range_name, hq_number, scope_number, department_name, range_prefix, cidr, number_of_ips, start_ip, end_ip, gateway, broadcast, subnet_mask, description FROM ip_ranges ORDER BY hq_number, scope_number"
            )
            
            total_reserved = 0
            total_available = 0
            
            for row in cursor.fetchall():
                record_id = row[0]
                range_name = row[1]
                hq_number = row[2]
                scope_number = row[3]
                department_name = row[4]
                prefix = row[5]
                cidr = row[6]
                number_of_ips = row[7] if row[7] else 0
                start_ip = row[8]
                end_ip = row[9]
                gateway = row[10]
                broadcast = row[11]
                subnet_mask = row[12]
                description = row[13]
                
                # Calculate reserved count for this specific HQ and Scope
                try:
                    cursor.execute(
                        "SELECT COUNT(*) FROM reserved_ips WHERE hq_number = ? AND scope_number = ?",
                        (hq_number, scope_number)
                    )
                    reserved_count = cursor.fetchone()[0]
                except Exception:
                    # If reserved_ips table doesn't exist or has issues, assume 0 reserved
                    reserved_count = 0
                
                # Calculate available IPs (total - reserved)
                available_count = max(0, number_of_ips - reserved_count)
                
                # Update totals
                total_reserved += reserved_count
                total_available += available_count
                
                # Insert with reserved and available counts
                self.tree.insert("", "end", values=(
                    hq_number,      # hq_number
                    scope_number,   # scope_number
                    department_name, # department_name
                    prefix,         # range_prefix
                    cidr,           # cidr
                    number_of_ips,  # number_of_ips
                    start_ip,       # start_ip
                    end_ip,         # end_ip
                    gateway,        # gateway
                    broadcast,      # broadcast
                    reserved_count, # reserved count
                    available_count # available count
                ))
                
                # Log the calculation for debugging
                with open(self.log_file, "a", encoding="utf-8") as f:
                    f.write(f"Range {prefix} (HQ{hq_number} Scope{scope_number}): Total={number_of_ips}, Reserved={reserved_count}, Available={available_count}\n")
            
            # Log summary
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"Total ranges loaded: {len(self.tree.get_children())}, Total reserved: {total_reserved}, Total available: {total_available}\n")
            
            print(f"📊 IP Ranges loaded: {len(self.tree.get_children())} ranges, {total_reserved} reserved, {total_available} available")
            
        except Exception as e:
            error_msg = f"خطا در بارگذاری محدوده‌های IP: {str(e)}"
            print(error_msg)
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"Error loading IP ranges: {str(e)}\n")

    def refresh_ranges_display(self):
        """Refresh the IP ranges display to show updated reserved counts"""
        try:
            self.load_ranges()
            print("🔄 IP Ranges display refreshed")
        except Exception as e:
            print(f"خطا در به‌روزرسانی نمایش: {e}")

    def update_reserved_count_for_range(self, hq_number, scope_number):
        """Update reserved count for a specific range"""
        try:
            # Find the item in the tree
            for item in self.tree.get_children():
                values = self.tree.item(item, "values")
                if str(values[0]) == str(hq_number) and str(values[1]) == str(scope_number):
                    # Get current reserved count
                    cursor = self.conn.cursor()
                    cursor.execute(
                        "SELECT COUNT(*) FROM reserved_ips WHERE hq_number = ? AND scope_number = ?",
                        (hq_number, scope_number)
                    )
                    reserved_count = cursor.fetchone()[0]
                    
                    # Calculate available count
                    number_of_ips = int(values[5])
                    available_count = max(0, number_of_ips - reserved_count)
                    
                    # Update the item
                    new_values = list(values)
                    new_values[10] = str(reserved_count)  # reserved count - convert to string
                    new_values[11] = str(available_count) # available count - convert to string
                    
                    self.tree.item(item, values=new_values)
                    
                    print(f"📈 Updated reserved count for HQ{hq_number} Scope{scope_number}: {reserved_count}")
                    break
                    
        except Exception as e:
            print(f"خطا در به‌روزرسانی تعداد رزرو: {e}")

    def load_reserved_ips(self):
        """Load reserved IPs into the tree view"""
        # This method is kept for compatibility but simplified
        pass

    def on_tree_select(self, event):
        """When a row in the main IP range table is selected, show all reserved IPs for that range with full details below."""
        try:
            selected = self.tree.selection()
            if not selected:
                return
            values = self.tree.item(selected[0], "values")
            hq_number = values[0]
            scope_number = values[1]
            cursor = self.conn.cursor()
            cursor.execute(
                "SELECT ip_address, hq_number, scope_number, username, department, national_code, reserved_at FROM reserved_ips WHERE hq_number = ? AND scope_number = ?",
                (hq_number, scope_number)
            )
            rows = cursor.fetchall()
            self.reserved_tree.delete(*self.reserved_tree.get_children())
            for row in rows:
                self.reserved_tree.insert("", "end", values=row)
        except Exception as e:
            print(f"Error loading reserved IPs: {e}")

    def load_reserved_ips_for_hq_scope(self, hq_number, scope_number):
        """Load reserved IPs for a specific HQ and Scope"""
        # This method is simplified since we don't have reserved_tree anymore
        try:
            cursor = self.conn.cursor()
            
            # جستجوی IP های رزرو شده برای HQ و Scope مشخص
            cursor.execute(
                "SELECT COUNT(*) FROM reserved_ips WHERE hq_number = ? AND scope_number = ?",
                (hq_number, scope_number)
            )
            reserved_count = cursor.fetchone()[0]
            
            # نمایش تعداد IP های رزرو شده
            print(f"تعداد IP های رزرو شده برای HQ{hq_number} Scope{scope_number}: {reserved_count}")
            
            # ثبت در لاگ
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"Loaded {reserved_count} reserved IPs for HQ{hq_number} Scope{scope_number}\n")
                
        except Exception as e:
            error_msg = f"خطا در بارگذاری IP های رزرو شده: {str(e)}"
            print(error_msg)
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"Error loading reserved IPs: {str(e)}\n")

    def _validate_ip_prefix(self, prefix):
        """Validate IP address format"""
        pattern = r"^(?:25[0-5]|2[0-4][0-9]|[0-1]?[0-9][0-9]?)(?:\.(?:25[0-5]|2[0-4][0-9]|[0-1]?[0-9][0-9]?)){3}$"
        return bool(re.match(pattern, prefix))

    def validate_form(self):
        """Validate all form fields"""
        errors = []
        
        # Check required fields
        required_fields = {
            'hq_number': self.hq_number_entry.get().strip(),
            'scope_number': self.scope_number_entry.get().strip(),
            'department_name': self.department_name_entry.get().strip(),
            'range_prefix': self.range_prefix_entry.get().strip(),
            'cidr': self.cidr_entry.get().strip(),
            'number_of_ips': self.num_ips_entry.get().strip()
        }
        
        # Check if any field is empty
        empty_fields = []
        for field_name, value in required_fields.items():
            if not value:
                empty_fields.append(field_name)
        
        if empty_fields:
            errors.append(f"فیلدهای زیر الزامی است: {', '.join(empty_fields)}")
            # Log validation error
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"Validation error: Empty fields: {', '.join(empty_fields)}\n")
            return errors  # Return early to avoid multiple error messages
        
        # Validate numeric fields
        try:
            hq_num = int(required_fields['hq_number'])
            if hq_num <= 0:
                errors.append("شماره HQ باید عدد مثبت باشد")
        except ValueError:
            errors.append("شماره HQ باید عدد باشد")
        
        try:
            scope_num = int(required_fields['scope_number'])
            if scope_num <= 0:
                errors.append("شماره Scope باید عدد مثبت باشد")
        except ValueError:
            errors.append("شماره Scope باید عدد باشد")
        
        # Validate department_name (alphabetic)
        if not required_fields['department_name'].isalpha():
            errors.append("نام دپارتمان باید حروف باشد")
        
        # Validate IP address format
        if not self._validate_ip_prefix(required_fields['range_prefix']):
            errors.append("فرمت آدرس IP نامعتبر است")
        
        # Validate CIDR
        try:
            cidr = int(required_fields['cidr'])
            if not (0 <= cidr <= 32):
                errors.append("CIDR باید بین 0 تا 32 باشد")
        except ValueError:
            errors.append("CIDR باید عدد باشد")
        
        # Validate number of IPs
        try:
            num_ips = int(required_fields['number_of_ips'])
            if num_ips <= 0:
                errors.append("تعداد IP باید عدد مثبت باشد")
        except ValueError:
            errors.append("تعداد IP باید عدد باشد")
        
        # Check for duplicate HQ/Scope combination
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "SELECT COUNT(*) FROM ip_ranges WHERE hq_number = ? AND scope_number = ?",
                (required_fields['hq_number'], required_fields['scope_number'])
            )
            count = cursor.fetchone()[0]
            if count > 0:
                errors.append(f"برای HQ {required_fields['hq_number']} و Scope {required_fields['scope_number']} قبلاً محدوده IP تعریف شده است")
        except Exception as e:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"Error checking duplicate HQ/Scope: {str(e)}\n")
        
        # Log all validation errors
        if errors:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"Validation errors: {', '.join(errors)}\n")
        
        return errors

    def submit(self):
        """Submit the form"""
        try:
            # Validate form first
            validation_errors = self.validate_form()
            if validation_errors:
                error_message = "\n".join(validation_errors)
                messagebox.showerror("خطا در اعتبارسنجی", error_message)
                return
            
            hq_number = self.hq_number_entry.get().strip()
            scope_number = self.scope_number_entry.get().strip()
            department_name = self.department_name_entry.get().strip()
            range_prefix = self.range_prefix_entry.get().strip()
            number_of_ips = self.num_ips_entry.get().strip()
            cidr = self.cidr_entry.get().strip()
            
            # Check for overlap
            has_overlap, overlapping_ranges = is_ip_range_overlap(range_prefix, int(cidr), self.conn)
            if has_overlap:
                # Create detailed overlap message
                overlap_details = []
                for overlap in overlapping_ranges:
                    overlap_details.append(f"HQ: {overlap['hq_number']}, Scope: {overlap['scope_number']} ({overlap['prefix']}/{overlap['cidr']})")
                
                overlap_message = "این محدوده IP با محدوده‌های زیر همپوشانی دارد:\n\n" + "\n".join(overlap_details)
                messagebox.showerror("خطای همپوشانی IP", overlap_message)
                return
            
            # Calculate start and end IPs
            start_ip_int = parse_range_prefix(range_prefix)
            end_ip_int = start_ip_int + (2 ** (32 - int(cidr))) - 1
            
            # Calculate gateway (second IP in range)
            gateway_int = start_ip_int + 1
            gateway = self.int_to_ip(gateway_int)
            
            # Calculate broadcast (last IP in range)
            broadcast = self.int_to_ip(end_ip_int)
            
            # Convert to IP strings
            start_ip = self.int_to_ip(start_ip_int)
            end_ip = self.int_to_ip(end_ip_int)
            
            # Generate range_name from HQ and Scope
            range_name = f"HQ{hq_number}_Scope{scope_number}_{department_name}"
            
            cursor = self.conn.cursor()
            cursor.execute(
                """INSERT INTO ip_ranges 
                   (range_name, hq_number, scope_number, department_name, range_prefix, cidr, number_of_ips, start_ip, end_ip, gateway, broadcast, subnet_mask, description, created_at, updated_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (range_name, hq_number, scope_number, department_name, range_prefix, cidr, number_of_ips, start_ip, end_ip, gateway, broadcast, f"/{cidr}", f"HQ{hq_number} Scope{scope_number} {department_name}", datetime.now(), datetime.now())
            )
            self.conn.commit()
            
            if hasattr(self, 'app') and self.app:
                self.app.show_success_toast("محدوده IP با موفقیت ثبت شد")  # Toast for successful IP range addition
            else:
                messagebox.showinfo("موفقیت", "محدوده IP با موفقیت ثبت شد.")
            self.clear_form()
            self.load_ranges()
            
            # Log success
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"IP range added: {range_prefix}/{cidr} for HQ{hq_number} Scope{scope_number} Dept{department_name}\n")
                
        except Exception as e:
            error_msg = f"خطا در ثبت محدوده IP: {str(e)}"
            messagebox.showerror("خطا", error_msg)
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"Error adding IP range: {str(e)}\n")

    def delete_ip_range(self):
        """Delete selected IP range"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("هشدار", "لطفاً یک محدوده IP انتخاب کنید.")
            return
        
        if messagebox.askyesno("تایید", "آیا از حذف این محدوده IP اطمینان دارید؟"):
            try:
                values = self.tree.item(selected[0], "values")
                range_prefix = values[3]
                
                cursor = self.conn.cursor()
                cursor.execute("DELETE FROM ip_ranges WHERE range_prefix = ?", (range_prefix,))
                self.conn.commit()
                
                if hasattr(self, 'app') and self.app:
                    self.app.show_success_toast("محدوده IP با موفقیت حذف شد")  # Toast for successful IP range deletion
                else:
                    messagebox.showinfo("موفقیت", "محدوده IP با موفقیت حذف شد.")
                self.clear_form()
                self.load_ranges()
                
                with open(self.log_file, "a", encoding="utf-8") as f:
                    f.write(f"IP range deleted: {range_prefix}\n")
                    
            except Exception as e:
                error_msg = f"خطا در حذف محدوده IP: {str(e)}"
                messagebox.showerror("خطا", error_msg)
                with open(self.log_file, "a", encoding="utf-8") as f:
                    f.write(f"Error deleting IP range: {str(e)}\n")

    def export_pdf(self):
        """Export IP ranges to PDF"""
        try:
            cursor = self.conn.cursor()
            # Use the same SELECT statement as load_ranges for consistency
            cursor.execute(
                "SELECT hq_number, scope_number, department_name, range_prefix, cidr, number_of_ips, start_ip, end_ip, gateway, broadcast FROM ip_ranges"
            )
            ranges = cursor.fetchall()
            
            if not ranges:
                messagebox.showinfo("اطلاعات", "هیچ محدوده IP‌ای برای خروجی وجود ندارد.")
                return
            
            # Try to import reportlab for PDF generation
            try:
                from reportlab.lib.pagesizes import A4, landscape
                from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
                from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
                from reportlab.lib.units import inch, cm
                from reportlab.pdfbase import pdfmetrics
                from reportlab.pdfbase.ttfonts import TTFont
                from reportlab.lib import colors
                
                # Register Persian font if available
                try:
                    pdfmetrics.registerFont(TTFont('Persian', 'Vazirmatn-Black.ttf'))
                    persian_font = 'Persian'
                except:
                    persian_font = 'Helvetica'
                
                # Ask user for filename
                filename = asksaveasfilename(
                    defaultextension='.pdf',
                    filetypes=[('PDF files', '*.pdf')],
                    initialfile='ip_ranges_report.pdf',
                    title='ذخیره فایل PDF'
                )
                if not filename:
                    return
                doc = SimpleDocTemplate(filename, pagesize=landscape(A4))
                
                # Create story (content)
                story = []
                styles = getSampleStyleSheet()
                
                # Title
                title_style = ParagraphStyle(
                    'CustomTitle',
                    parent=styles['Heading1'],
                    fontSize=18,
                    spaceAfter=30,
                    alignment=1,  # Center
                    fontName=persian_font
                )
                title = Paragraph("گزارش محدوده‌های IP", title_style)
                story.append(title)
                story.append(Spacer(1, 20))
                
                # Table data with proper column headers
                if self.language == "fa":
                    headers = ['HQ', 'Scope', 'Dept', 'IP Range', 'CIDR', 'IPs', 'Start IP', 'End IP', 'Gateway', 'Broadcast']
                else:
                    headers = ['HQ', 'Scope', 'Dept', 'IP Range', 'CIDR', 'IPs', 'Start IP', 'End IP', 'Gateway', 'Broadcast']
                
                table_data = [headers]
                
                for range_data in ranges:
                    table_data.append([
                        str(range_data[0]),  # hq_number
                        str(range_data[1]),  # scope_number
                        str(range_data[2]),  # department_name
                        str(range_data[3]),  # range_prefix
                        str(range_data[4]),  # cidr
                        str(range_data[5]),  # number_of_ips
                        str(range_data[6]),  # start_ip
                        str(range_data[7]),  # end_ip
                        str(range_data[8]),  # gateway
                        str(range_data[9])   # broadcast
                    ])
                
                # Calculate column widths for landscape A4
                page_width = landscape(A4)[0]
                available_width = page_width - 2*cm  # 2cm margins
                
                # Define column widths (proportional to content)
                col_widths = [
                    1.5*cm,  # HQ
                    1.5*cm,  # Scope
                    2*cm,    # Dept
                    3*cm,    # IP Range
                    1.5*cm,  # CIDR
                    1.5*cm,  # IPs
                    3*cm,    # Start IP
                    3*cm,    # End IP
                    3*cm,    # Gateway
                    3*cm     # Broadcast
                ]
                
                # Create table with better styling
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
                summary_text = f"تعداد کل محدوده‌های IP: {len(ranges)}"
                if self.language != "fa":
                    summary_text = f"Total IP Ranges: {len(ranges)}"
                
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
                timestamp_text = f"تاریخ گزارش: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                if self.language != "fa":
                    timestamp_text = f"Report Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                
                timestamp = Paragraph(timestamp_text, summary_style)
                story.append(timestamp)
                
                # Build PDF
                doc.build(story)
                
                if hasattr(self, 'app') and self.app:
                    self.app.show_success_toast(f"گزارش PDF در فایل {filename} ذخیره شد")  # Toast for successful PDF export
                else:
                    messagebox.showinfo("موفقیت", f"گزارش PDF در فایل {filename} ذخیره شد.")
                
                # Log the export
                with open(self.log_file, "a", encoding="utf-8") as f:
                    f.write(f"PDF report exported: {filename} with {len(ranges)} records\n")
                
            except ImportError:
                # Fallback to text file if reportlab is not available
                self._export_text_report(ranges)
                return
                
        except Exception as e:
            error_msg = f"خطا در خروجی گزارش: {str(e)}"
            messagebox.showerror("خطا", error_msg)
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"Error exporting report: {str(e)}\n")

    def _export_text_report(self, ranges):
        """Export to text file as fallback"""
        try:
            # Create detailed text report
            report = "گزارش محدوده‌های IP\n"
            report += "=" * 80 + "\n\n"
            
            # Add summary
            report += f"تعداد کل محدوده‌های IP: {len(ranges)}\n"
            report += "=" * 80 + "\n\n"
            
            # Table header
            report += f"{'HQ':<8} {'Scope':<8} {'Dept':<12} {'Range':<15} {'CIDR':<6} {'IPs':<8} {'Start IP':<15} {'End IP':<15} {'Gateway':<15} {'Broadcast':<15}\n"
            report += "-" * 120 + "\n"
            
            for range_data in ranges:
                report += f"{str(range_data[0]):<8} {str(range_data[1]):<8} {str(range_data[2]):<12} {str(range_data[3]):<15} {str(range_data[4]):<6} {str(range_data[5]):<8} {str(range_data[6]):<15} {str(range_data[7]):<15} {str(range_data[8]):<15} {str(range_data[9]):<15}\n"
            
            # Save to file
            filename = f"ip_ranges_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            with open(filename, "w", encoding="utf-8") as f:
                f.write(report)
            
            messagebox.showinfo("موفقیت", f"گزارش در فایل {filename} ذخیره شد. (برای PDF نیاز به نصب reportlab است)")
            
            # Log the export
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"Text report exported: {filename} with {len(ranges)} records\n")
            
        except Exception as e:
            error_msg = f"خطا در خروجی گزارش: {str(e)}"
            messagebox.showerror("خطا", error_msg)
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"Error exporting text report: {str(e)}\n")

    def show_log(self):
        """Show log viewer"""
        log_window = tk.Toplevel(self)
        log_window.title("مشاهده لاگ" if self.language == "fa" else "Log Viewer")
        log_window.geometry("600x400")
        
        # Text widget for log
        text_widget = tk.Text(log_window, wrap=tk.WORD, font=("Courier", 10))
        text_widget.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(log_window, orient="vertical", command=text_widget.yview)
        scrollbar.pack(side="right", fill="y")
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        # Buttons frame
        button_frame = ttk.Frame(log_window)
        button_frame.pack(fill="x", padx=10, pady=5)
        
        def copy_log():
            """Copy log to clipboard"""
            try:
                log_content = text_widget.get(1.0, tk.END)
                log_window.clipboard_clear()
                log_window.clipboard_append(log_content)
                messagebox.showinfo("موفقیت", "لاگ در کلیپ‌بورد کپی شد.")
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در کپی کردن: {e}")
        
        def clear_log():
            """Clear log file"""
            try:
                with open(self.log_file, 'w', encoding='utf-8') as f:
                    f.write("")
                text_widget.delete(1.0, tk.END)
                messagebox.showinfo("موفقیت", "لاگ پاک شد.")
            except Exception as e:
                messagebox.showerror("خطا", f"خطا در پاک کردن لاگ: {e}")
        
        # Buttons
        ttk.Button(button_frame, text="کپی لاگ", command=copy_log).pack(side="left", padx=5)
        ttk.Button(button_frame, text="پاک کردن لاگ", command=clear_log).pack(side="left", padx=5)
        
        # Load log content
        try:
            with open(self.log_file, 'r', encoding='utf-8') as f:
                log_content = f.read()
                text_widget.insert(1.0, log_content)
        except Exception as e:
            text_widget.insert(1.0, f"خطا در خواندن لاگ: {e}")
        
        # Bind close event to clear log
        def on_log_close():
            try:
                with open(self.log_file, 'w', encoding='utf-8') as f:
                    f.write("")
            except:
                pass
            log_window.destroy()
        
        log_window.protocol("WM_DELETE_WINDOW", on_log_close)

    def backup_db(self):
        """Backup database"""
        try:
            backup_name = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
            backup_path = os.path.join(os.path.dirname(self.db_name), backup_name)
            
            # Copy database file
            import shutil
            shutil.copy2(self.db_name, backup_path)
            
            messagebox.showinfo("موفقیت", f"پشتیبان در {backup_name} ذخیره شد.")
            
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"Database backed up: {backup_name}\n")
                
        except Exception as e:
            error_msg = f"خطا در پشتیبان‌گیری: {str(e)}"
            messagebox.showerror("خطا", error_msg)
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"Error backing up database: {str(e)}\n")

    def optimize_db(self):
        """Optimize database"""
        try:
            cursor = self.conn.cursor()
            cursor.execute("VACUUM")
            cursor.execute("ANALYZE")
            self.conn.commit()
            messagebox.showinfo("موفقیت", "دیتابیس بهینه شد (VACUUM & ANALYZE)")
            
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write("Database optimized\n")
                
        except Exception as e:
            error_msg = f"خطا در بهینه‌سازی: {str(e)}"
            messagebox.showerror("خطا", error_msg)
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"Error optimizing database: {str(e)}\n")

    def ensure_indexes(self):
        """Ensure database indexes exist"""
        try:
            cursor = self.conn.cursor()
            cursor.execute(
                "CREATE INDEX IF NOT EXISTS idx_ip_ranges_hq_scope ON ip_ranges(hq_number, scope_number)"
            )
            cursor.execute(
                "CREATE INDEX IF NOT EXISTS idx_reserved_ips_ip ON reserved_ips(ip_address)"
            )
            cursor.execute(
                "CREATE INDEX IF NOT EXISTS idx_ip_ranges_department ON ip_ranges(department_name)"
            )
            self.conn.commit()
        except Exception as e:
            with open(self.log_file, "a", encoding="utf-8") as f:
                f.write(f"Index Error: {str(e)}\n")

    def show(self):
        """Show the form and load data"""
        self.ensure_indexes()
        self.load_ranges()
        self.load_reserved_ips()
        self._create_reservation_tab()

    def _create_widgets(self):
        try:
            # مقداردهی اولیه امن حذف شد؛ فقط مقداردهی هنگام ساخت ویجت
            # ... existing code ...
            self.notebook = ttk.Notebook(self)
            self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
            # تغییر نام منوی اصلی (در صورت نمایش یا استفاده در جایی)
            self.notebook_name = "مدیریت IPها" if self.language == "fa" else "IP Management"

            # Tab 1: IP Range Management
            self.main_frame = ttk.Frame(self.notebook)
            self.notebook.add(self.main_frame, text="DEFINE IP RANGE")

            # Tab 2: IP Reservation
            self.reservation_frame = ttk.Frame(self.notebook)
            self.notebook.add(self.reservation_frame, text="رزرو IP" if self.language == "fa" else "IP RESERVATION")
            ttk.Label(self.reservation_frame, text="در این بخش فرم رزرو IP و جدول رزروها قرار خواهد گرفت.", font=self.custom_font).pack(pady=20)

            # Tab 3: Search
            self._create_define_tab()

            # Left frame for form
            left_frame = ttk.Frame(self.main_frame)
            left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
            
            # Form frame
            form_frame = ttk.LabelFrame(left_frame, text="فرم تعریف محدوده IP" if self.language == "fa" else "IP Range Form", padding=10)
            form_frame.pack(fill="x", pady=(0, 10))
            
            # Form fields
            ttk.Label(form_frame, text="شماره HQ:" if self.language == "fa" else "HQ Number:", font=self.custom_font).grid(row=0, column=0, sticky="w", pady=2)
            self.hq_number_entry = ttk.Entry(form_frame, font=self.custom_font)
            self.hq_number_entry.grid(row=0, column=1, sticky="ew", padx=(10, 0), pady=2)
            self.hq_number_entry.bind("<FocusIn>", lambda e: self._show_condition("hq"))
            self.hq_number_entry.bind("<FocusOut>", lambda e: self._clear_condition())
            
            ttk.Label(form_frame, text="شماره Scope:" if self.language == "fa" else "Scope Number:", font=self.custom_font).grid(row=1, column=0, sticky="w", pady=2)
            self.scope_number_entry = ttk.Entry(form_frame, font=self.custom_font)
            self.scope_number_entry.grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=2)
            self.scope_number_entry.bind("<FocusIn>", lambda e: self._show_condition("scope"))
            self.scope_number_entry.bind("<FocusOut>", lambda e: self._clear_condition())
            
            ttk.Label(form_frame, text="نام دپارتمان:" if self.language == "fa" else "Department Name:", font=self.custom_font).grid(row=2, column=0, sticky="w", pady=2)
            self.department_name_entry = ttk.Entry(form_frame, font=self.custom_font)
            self.department_name_entry.grid(row=2, column=1, sticky="ew", padx=(10, 0), pady=2)
            self.department_name_entry.bind("<FocusIn>", lambda e: self._show_condition("dept"))
            self.department_name_entry.bind("<FocusOut>", lambda e: self._clear_condition())
            
            ttk.Label(form_frame, text="محدوده IP:" if self.language == "fa" else "IP Range:", font=self.custom_font).grid(row=3, column=0, sticky="w", pady=2)
            self.range_prefix_entry = ttk.Entry(form_frame, font=self.custom_font)
            self.range_prefix_entry.grid(row=3, column=1, sticky="ew", padx=(10, 0), pady=2)
            self.range_prefix_entry.bind("<FocusIn>", lambda e: self._show_condition("prefix"))
            self.range_prefix_entry.bind("<FocusOut>", lambda e: self._clear_condition())
            
            ttk.Label(form_frame, text="تعداد IP:" if self.language == "fa" else "Number of IPs:", font=self.custom_font).grid(row=4, column=0, sticky="w", pady=2)
            self.num_ips_entry = ttk.Entry(form_frame, font=self.custom_font)
            self.num_ips_entry.grid(row=4, column=1, sticky="ew", padx=(10, 0), pady=2)
            self.num_ips_entry.bind("<KeyRelease>", self._on_num_ips_change)
            self.num_ips_entry.bind("<FocusIn>", lambda e: self._show_condition("num_ips"))
            self.num_ips_entry.bind("<FocusOut>", lambda e: self._clear_condition())
            
            ttk.Label(form_frame, text="CIDR:" if self.language == "fa" else "CIDR:", font=self.custom_font).grid(row=5, column=0, sticky="w", pady=2)
            self.cidr_entry = ttk.Entry(form_frame, font=self.custom_font)
            self.cidr_entry.grid(row=5, column=1, sticky="ew", padx=(10, 0), pady=2)
            self.cidr_entry.bind("<KeyRelease>", self._on_cidr_change)
            self.cidr_entry.bind("<FocusIn>", lambda e: self._show_condition("cidr"))
            self.cidr_entry.bind("<FocusOut>", lambda e: self._clear_condition())
            
            # Condition label
            self.condition_label = ttk.Label(form_frame, text="", font=self.custom_font, foreground="blue")
            self.condition_label.grid(row=6, column=0, columnspan=2, sticky="w", pady=(5, 0))
            
            # Buttons frame
            buttons_frame = ttk.Frame(form_frame)
            buttons_frame.grid(row=7, column=0, columnspan=2, pady=10)
            
            self.submit_btn = ttk.Button(buttons_frame, text="ثبت" if self.language == "fa" else "Submit", command=self.submit, style="Accent.TButton")
            self.submit_btn.pack(side="left", padx=(0, 5))
            
            ttk.Button(buttons_frame, text="پاک کردن" if self.language == "fa" else "Clear", command=self.clear_form).pack(side="left", padx=5)
            
            ttk.Button(buttons_frame, text="حذف" if self.language == "fa" else "Delete", command=self.delete_ip_range).pack(side="left", padx=5)
            
            # Configure grid weights
            form_frame.columnconfigure(1, weight=1)
            
            # Right frame for tables
            right_frame = ttk.Frame(self.main_frame)
            right_frame.pack(side="right", fill="both", expand=True)
            
            # IP Ranges table
            ranges_frame = ttk.LabelFrame(right_frame, text="محدوده‌های IP" if self.language == "fa" else "IP Ranges", padding=10)
            ranges_frame.pack(fill="both", expand=True, pady=(0, 10))
            
            # Create treeview with scrollbars
            tree_frame = ttk.Frame(ranges_frame)
            tree_frame.pack(fill="both", expand=True)
            
            self.tree = ttk.Treeview(tree_frame, columns=("hq", "scope", "dept", "range", "cidr", "ips", "start", "end", "gateway", "broadcast", "reserved", "available"), show="headings", height=8)
            
            # Configure columns
            if self.language == "fa":
                self.tree.heading("hq", text="HQ")
                self.tree.heading("scope", text="Scope")
                self.tree.heading("dept", text="دپارتمان")
                self.tree.heading("range", text="محدوده IP")
                self.tree.heading("cidr", text="CIDR")
                self.tree.heading("ips", text="تعداد IP")
                self.tree.heading("start", text="شروع IP")
                self.tree.heading("end", text="پایان IP")
                self.tree.heading("gateway", text="Gateway")
                self.tree.heading("broadcast", text="Broadcast")
                self.tree.heading("reserved", text="رزرو شده")
                self.tree.heading("available", text="آزاد")
            else:
                self.tree.heading("hq", text="HQ")
                self.tree.heading("scope", text="Scope")
                self.tree.heading("dept", text="Department")
                self.tree.heading("range", text="IP Range")
                self.tree.heading("cidr", text="CIDR")
                self.tree.heading("ips", text="IPs")
                self.tree.heading("start", text="Start IP")
                self.tree.heading("end", text="End IP")
                self.tree.heading("gateway", text="Gateway")
                self.tree.heading("broadcast", text="Broadcast")
                self.tree.heading("reserved", text="Reserved")
                self.tree.heading("available", text="Available")
            
            # Set column widths
            self.tree.column("hq", width=50)
            self.tree.column("scope", width=50)
            self.tree.column("dept", width=80)
            self.tree.column("range", width=100)
            self.tree.column("cidr", width=50)
            self.tree.column("ips", width=60)
            self.tree.column("start", width=100)
            self.tree.column("end", width=100)
            self.tree.column("gateway", width=100)
            self.tree.column("broadcast", width=100)
            self.tree.column("reserved", width=80)
            self.tree.column("available", width=80)
            
            # Add scrollbars
            tree_scroll_y = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
            tree_scroll_x = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
            self.tree.configure(yscrollcommand=tree_scroll_y.set, xscrollcommand=tree_scroll_x.set)
            
            # Pack tree and scrollbars
            self.tree.grid(row=0, column=0, sticky="nsew")
            tree_scroll_y.grid(row=0, column=1, sticky="ns")
            tree_scroll_x.grid(row=1, column=0, sticky="ew")
            
            self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)
            
            # جدول نمایش IPهای رزرو شده (move to right_frame, below ranges_frame)
            reserved_frame = ttk.LabelFrame(right_frame, text="IPهای رزرو شده" if self.language == "fa" else "Reserved IPs", padding=10)
            reserved_frame.pack(fill="x", padx=10, pady=(0, 10))

            # Create frame for reserved tree and scrollbars
            reserved_tree_frame = ttk.Frame(reserved_frame)
            reserved_tree_frame.pack(fill="both", expand=True)

            reserved_columns = ("ip", "hq", "scope", "username", "department", "national_code", "reserved_at")
            self.reserved_tree = ttk.Treeview(reserved_tree_frame, columns=reserved_columns, show="headings", height=5)
            if self.language == "fa":
                self.reserved_tree.heading("ip", text="آدرس IP")
                self.reserved_tree.heading("hq", text="HQ")
                self.reserved_tree.heading("scope", text="Scope")
                self.reserved_tree.heading("username", text="نام کاربر")
                self.reserved_tree.heading("department", text="دپارتمان")
                self.reserved_tree.heading("national_code", text="کد ملی")
                self.reserved_tree.heading("reserved_at", text="تاریخ رزرو")
            else:
                self.reserved_tree.heading("ip", text="IP Address")
                self.reserved_tree.heading("hq", text="HQ")
                self.reserved_tree.heading("scope", text="Scope")
                self.reserved_tree.heading("username", text="Username")
                self.reserved_tree.heading("department", text="Department")
                self.reserved_tree.heading("national_code", text="National Code")
                self.reserved_tree.heading("reserved_at", text="Reserved At")
            self.reserved_tree.column("ip", width=120)
            self.reserved_tree.column("hq", width=50)
            self.reserved_tree.column("scope", width=50)
            self.reserved_tree.column("username", width=120)
            self.reserved_tree.column("department", width=100)
            self.reserved_tree.column("national_code", width=100)
            self.reserved_tree.column("reserved_at", width=140)
            
            # Add scrollbars for reserved tree
            reserved_scroll_y = ttk.Scrollbar(reserved_tree_frame, orient="vertical", command=self.reserved_tree.yview)
            reserved_scroll_x = ttk.Scrollbar(reserved_tree_frame, orient="horizontal", command=self.reserved_tree.xview)
            self.reserved_tree.configure(yscrollcommand=reserved_scroll_y.set, xscrollcommand=reserved_scroll_x.set)
            
            # Pack reserved tree and scrollbars
            self.reserved_tree.grid(row=0, column=0, sticky="nsew")
            reserved_scroll_y.grid(row=0, column=1, sticky="ns")
            reserved_scroll_x.grid(row=1, column=0, sticky="ew")
            
            # Configure grid weights for reserved tree frame
            reserved_tree_frame.grid_rowconfigure(0, weight=1)
            reserved_tree_frame.grid_columnconfigure(0, weight=1)
            
            # Bottom buttons frame
            bottom_buttons = ttk.Frame(right_frame)
            bottom_buttons.pack(fill="x", pady=(10, 0))
            
            ttk.Button(bottom_buttons, text="خروجی PDF" if self.language == "fa" else "Export PDF", command=self.export_pdf).pack(side="left", padx=(0, 5))
            ttk.Button(bottom_buttons, text="نمایش لاگ" if self.language == "fa" else "Show Log", command=self.show_log).pack(side="left", padx=5)
            ttk.Button(bottom_buttons, text="پشتیبان گیری" if self.language == "fa" else "Backup DB", command=self.backup_db).pack(side="left", padx=5)
            ttk.Button(bottom_buttons, text="بهینه سازی" if self.language == "fa" else "Optimize DB", command=self.optimize_db).pack(side="left", padx=5)
            
            # Load initial data
            self.load_ranges()
            self._create_reservation_tab()
        except Exception as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "unexpected_error",
                f"Unexpected error in {current_func}: {str(e)}",
                {
                    "module": __name__,
                    "function": current_func,
                    "traceback": traceback.format_exc()
                }
            )
            self.show_error("خطای غیرمنتظره رخ داد.")
            raise

    def _on_destroy(self, event):
        """Cleanup when form is destroyed"""
        try:
            # Clear log file
            with open(self.log_file, 'w', encoding='utf-8') as f:
                f.write("")
            logging.info("Log cleared on form destroy")
        except Exception as e:
            print(f"Error clearing log: {e}")

    def int_to_ip(self, ip_int):
        """Convert integer to IP address string"""
        return f"{(ip_int >> 24) & 0xFF}.{(ip_int >> 16) & 0xFF}.{(ip_int >> 8) & 0xFF}.{ip_int & 0xFF}"

    def _create_reservation_tab(self):
        frame = self.reservation_frame
        for widget in frame.winfo_children():
            widget.destroy()
        # --- New Minimal UI (always, no legacy toggle) ---
        lang = self.language
        is_fa = lang == 'fa'
        # Labels
        lbl_hq = "شماره HQ:" if is_fa else "HQ Number:"
        lbl_scope = "شماره Scope:" if is_fa else "Scope Number:"
        lbl_dept = "دپارتمان:" if is_fa else "Department:"
        lbl_ip = "آدرس IP:" if is_fa else "IP Address:"
        lbl_user = "نام کاربر:" if is_fa else "Username:"
        lbl_natcode = "کد ملی:" if is_fa else "National Code:"
        btn_reserve = "رزرو IP" if is_fa else "Reserve IP"
        btn_show_reserved = "نمایش رزروها" if is_fa else "Show Reservations"
        tbl_reserved = "IPهای رزرو شده" if is_fa else "Reserved IPs"
        th_ip = "آدرس IP" if is_fa else "IP Address"
        th_user = "نام کاربر" if is_fa else "Username"
        th_dept = "دپارتمان" if is_fa else "Department"
        th_natcode = "کد ملی" if is_fa else "National Code"
        th_reserved_at = "تاریخ رزرو" if is_fa else "Reserved At"
        btn_edit = "ویرایش" if is_fa else "Edit"
        btn_delete = "حذف" if is_fa else "Delete"
        
        # Layout
        top_frame = ttk.Frame(frame)
        top_frame.pack(fill="x", pady=10)
        
        # HQ and Scope inputs
        ttk.Label(top_frame, text=lbl_hq, font=self.custom_font).grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.res_hq_entry = ttk.Entry(top_frame, font=self.custom_font, width=8)
        self.res_hq_entry.grid(row=0, column=1, padx=5, pady=2)
        
        ttk.Label(top_frame, text=lbl_scope, font=self.custom_font).grid(row=0, column=2, padx=5, pady=2, sticky="w")
        self.res_scope_entry = ttk.Entry(top_frame, font=self.custom_font, width=8)
        self.res_scope_entry.grid(row=0, column=3, padx=5, pady=2)
        
        # Show Reservations button
        show_btn = ttk.Button(top_frame, text=btn_show_reserved, command=self._load_reserved_ips)
        show_btn.grid(row=0, column=4, padx=10, pady=2)
        
        # Department and IP fields
        ttk.Label(top_frame, text=lbl_dept, font=self.custom_font).grid(row=1, column=0, padx=5, pady=2, sticky="w")
        self.res_dept_entry = ttk.Entry(top_frame, font=self.custom_font, state="readonly", width=18)
        self.res_dept_entry.grid(row=1, column=1, padx=5, pady=2, sticky="w")
        
        ttk.Label(top_frame, text=lbl_ip, font=self.custom_font).grid(row=1, column=2, padx=5, pady=2, sticky="w")
        self.res_ip_combo = ttk.Combobox(top_frame, font=self.custom_font, state="readonly", width=18)
        self.res_ip_combo.grid(row=1, column=3, padx=5, pady=2, sticky="w")
        
        # User and National Code fields
        ttk.Label(top_frame, text=lbl_user, font=self.custom_font).grid(row=2, column=0, padx=5, pady=2, sticky="w")
        self.res_user_entry = ttk.Entry(top_frame, font=self.custom_font, width=18)
        self.res_user_entry.grid(row=2, column=1, padx=5, pady=2, sticky="w")
        
        ttk.Label(top_frame, text=lbl_natcode, font=self.custom_font).grid(row=2, column=2, padx=5, pady=2, sticky="w")
        self.res_natcode_entry = ttk.Entry(top_frame, font=self.custom_font, width=18)
        self.res_natcode_entry.grid(row=2, column=3, padx=5, pady=2, sticky="w")
        
        # Bind HQ/Scope change to auto-load data
        def on_hq_scope_change(event=None):
            try:
                hq = self.res_hq_entry.get().strip()
                scope = self.res_scope_entry.get().strip()
                
                if hq and scope:
                    # Validate HQ and Scope are numbers
                    if not hq.isdigit() or not scope.isdigit():
                        messagebox.showerror("خطا", "HQ و Scope باید عدد باشند")
                        return
                    
                    # Check if range exists
                    cursor = self.conn.cursor()
                    cursor.execute("SELECT COUNT(*) FROM ip_ranges WHERE hq_number=? AND scope_number=?", (hq, scope))
                    count = cursor.fetchone()[0]
                    
                    if count == 0:
                        messagebox.showwarning("هشدار", f"هیچ محدوده IP برای HQ{hq} Scope{scope} یافت نشد")
                        self.res_ip_combo["values"] = []
                        self.res_dept_entry.config(state="normal")
                        self.res_dept_entry.delete(0, "end")
                        self.res_dept_entry.config(state="readonly")
                        return
                    
                    # Load reserved IPs and available IPs
                    self._load_reserved_ips()
                else:
                    # Clear if HQ or Scope is empty
                    self.res_ip_combo["values"] = []
                    self.res_dept_entry.config(state="normal")
                    self.res_dept_entry.delete(0, "end")
                    self.res_dept_entry.config(state="readonly")
                    
            except Exception as e:
                print(f"Error in on_hq_scope_change: {e}")
                messagebox.showerror("خطا", f"خطا در بارگذاری اطلاعات: {str(e)}")
        
        self.res_hq_entry.bind("<FocusOut>", on_hq_scope_change)
        self.res_scope_entry.bind("<FocusOut>", on_hq_scope_change)
        
        # --- Reservation form submit ---
        def on_reserve():
            hq = self.res_hq_entry.get().strip()
            scope = self.res_scope_entry.get().strip()
            ip = self.res_ip_combo.get().strip()
            username = self.res_user_entry.get().strip()
            natcode = self.res_natcode_entry.get().strip()
            dept = self.res_dept_entry.get().strip()
            
            if not (hq and scope and ip and username and natcode and dept):
                messagebox.showerror("Error" if not is_fa else "خطا", "All fields are required." if not is_fa else "همه فیلدها الزامی است.")
                return
                
            if not natcode.isdigit() or len(natcode) != 10:
                messagebox.showerror("Error" if not is_fa else "خطا", "National code must be 10 digits." if not is_fa else "کد ملی باید ۱۰ رقم باشد.")
                return
                
            cursor = self.conn.cursor()
            cursor.execute("SELECT 1 FROM reserved_ips WHERE national_code=?", (natcode,))
            if cursor.fetchone():
                messagebox.showerror("Error" if not is_fa else "خطا", "This national code already has a reserved IP." if not is_fa else "برای این کد ملی قبلاً IP رزرو شده است.")
                return
                
            cursor.execute("INSERT INTO reserved_ips (hq_number, scope_number, ip_address, username, department, national_code) VALUES (?, ?, ?, ?, ?, ?)", (hq, scope, ip, username, dept, natcode))
            self.conn.commit()
            
            if hasattr(self, 'app') and self.app:
                self.app.show_success_toast("IP با موفقیت رزرو شد")  # Toast for successful IP reservation
            else:
                messagebox.showinfo(get_safe_text(self.language, "success", "Success"), get_safe_text(self.language, "ip_reserved", "IP reserved"))
            
            # Clear form fields
            self.res_user_entry.delete(0, "end")
            self.res_natcode_entry.delete(0, "end")
            
            # Reload reserved IPs table and update available IPs
            self._load_reserved_ips()
            
        ttk.Button(frame, text=btn_reserve, command=on_reserve).pack(pady=5)
        
        # --- Table of reserved IPs with scrollbars ---
        reserved_frame = ttk.LabelFrame(frame, text=tbl_reserved, padding=10)
        reserved_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Create frame for treeview and scrollbars
        tree_frame = ttk.Frame(reserved_frame)
        tree_frame.pack(fill="both", expand=True)
        
        # Create treeview with scrollbars
        columns = ("ip", "username", "department", "national_code", "reserved_at")
        self.res_reserved_tree = ttk.Treeview(tree_frame, columns=columns, show="headings", height=8)
        
        # Configure columns
        column_widths = [120, 120, 120, 120, 150]  # Adjusted widths
        for col, txt, width in zip(columns, [th_ip, th_user, th_dept, th_natcode, th_reserved_at], column_widths):
            self.res_reserved_tree.heading(col, text=txt)
            self.res_reserved_tree.column(col, width=width, minwidth=80)
        
        # Add scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.res_reserved_tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.res_reserved_tree.xview)
        self.res_reserved_tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack treeview and scrollbars
        self.res_reserved_tree.grid(row=0, column=0, sticky="nsew")
        v_scrollbar.grid(row=0, column=1, sticky="ns")
        h_scrollbar.grid(row=1, column=0, sticky="ew")
        
        # Configure grid weights
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # --- Edit/Delete buttons ---
        btns_frame = ttk.Frame(frame)
        btns_frame.pack(fill="x", pady=5)
        edit_btn = ttk.Button(btns_frame, text=btn_edit, state="disabled")
        delete_btn = ttk.Button(btns_frame, text=btn_delete, state="disabled")
        edit_btn.pack(side="left", padx=10)
        delete_btn.pack(side="left", padx=10)
        
        # Enable/disable buttons on selection
        def on_select(event=None):
            sel = self.res_reserved_tree.selection()
            state = "normal" if sel else "disabled"
            edit_btn.config(state=state)
            delete_btn.config(state=state)
        self.res_reserved_tree.bind("<<TreeviewSelect>>", on_select)
        
        # Edit logic
        def on_edit():
            sel = self.res_reserved_tree.selection()
            if not sel:
                return
            vals = self.res_reserved_tree.item(sel[0], "values")
            # Simple edit: allow only username to be changed
            import tkinter.simpledialog as sd
            new_user = sd.askstring("Edit Username" if not is_fa else "ویرایش نام کاربر", "Enter new username:" if not is_fa else "نام جدید کاربر را وارد کنید:", initialvalue=vals[1])
            if new_user and new_user.strip():
                cursor = self.conn.cursor()
                cursor.execute("UPDATE reserved_ips SET username=? WHERE ip_address=? AND hq_number=? AND scope_number=?", (new_user.strip(), vals[0], self.res_hq_entry.get().strip(), self.res_scope_entry.get().strip()))
                self.conn.commit()
                self._load_reserved_ips()  # Reload table
        edit_btn.config(command=on_edit)
        
        # Delete logic
        def on_delete():
            sel = self.res_reserved_tree.selection()
            if not sel:
                return
            vals = self.res_reserved_tree.item(sel[0], "values")
            if messagebox.askyesno("Confirm Delete" if not is_fa else "تأیید حذف", "Delete this reservation?" if not is_fa else "آیا از حذف این رزرو مطمئن هستید؟"):
                cursor = self.conn.cursor()
                cursor.execute("DELETE FROM reserved_ips WHERE ip_address=? AND hq_number=? AND scope_number=?", (vals[0], self.res_hq_entry.get().strip(), self.res_scope_entry.get().strip()))
                self.conn.commit()
                self._load_reserved_ips()  # Reload table
        delete_btn.config(command=on_delete)
        
        # Initialize empty table
        self._load_reserved_ips()

    def _load_reserved_ips(self):
        """Load reserved IPs for current HQ and Scope"""
        hq = self.res_hq_entry.get().strip()
        scope = self.res_scope_entry.get().strip()
        
        # Clear table
        self.res_reserved_tree.delete(*self.res_reserved_tree.get_children())
        
        if not (hq and scope):
            self.res_ip_combo["values"] = []
            return
            
        cursor = self.conn.cursor()
        
        # Load reserved IPs
        cursor.execute("SELECT ip_address, username, department, national_code, reserved_at FROM reserved_ips WHERE hq_number=? AND scope_number=?", (hq, scope))
        for row in cursor.fetchall():
            self.res_reserved_tree.insert("", "end", values=row)
        
        # Update department and available IPs
        cursor.execute("SELECT department_name, range_prefix, cidr, start_ip, end_ip, gateway FROM ip_ranges WHERE hq_number=? AND scope_number=?", (hq, scope))
        row = cursor.fetchone()
        if row:
            dept, prefix, cidr, start_ip, end_ip, gateway = row
            self.res_dept_entry.config(state="normal")
            self.res_dept_entry.delete(0, "end")
            self.res_dept_entry.insert(0, dept)
            self.res_dept_entry.config(state="readonly")
            
            # Calculate all IPs in the range
            start_ip_int = self.ip_to_int(start_ip)
            end_ip_int = self.ip_to_int(end_ip)
            
            # Generate all IPs in range
            all_ips = []
            for ip_int in range(start_ip_int, end_ip_int + 1):
                all_ips.append(self.int_to_ip(ip_int))
            
            # Get reserved IPs
            reserved_ips = set()
            cursor.execute("SELECT ip_address FROM reserved_ips WHERE hq_number=? AND scope_number=?", (hq, scope))
            reserved_ips.update(r[0] for r in cursor.fetchall())
            
            # Filter available IPs (exclude NET ID, BROADCAST ID, GATEWAY)
            network_id = start_ip  # First IP in range
            broadcast_id = end_ip   # Last IP in range
            gateway_ip = gateway    # Gateway IP
            
            # IPs that cannot be reserved
            non_reservable_ips = {network_id, broadcast_id, gateway_ip}
            
            # Filter available IPs
            available_ips = []
            for ip in all_ips:
                if (ip not in reserved_ips and 
                    ip not in non_reservable_ips):
                    available_ips.append(ip)
            
            # Sort available IPs
            available_ips.sort(key=lambda x: self.ip_to_int(x))
            
            self.res_ip_combo["values"] = available_ips
            if available_ips:
                self.res_ip_combo.current(0)
            else:
                self.res_ip_combo.set("")
                
            # Log for debugging
            print(f"📊 IP Range: {start_ip} - {end_ip}")
            print(f"   Network ID: {network_id}")
            print(f"   Gateway: {gateway_ip}")
            print(f"   Broadcast: {broadcast_id}")
            print(f"   Reserved IPs: {len(reserved_ips)}")
            print(f"   Available IPs: {len(available_ips)}")
            
        else:
            # Clear department if no range found
            self.res_dept_entry.config(state="normal")
            self.res_dept_entry.delete(0, "end")
            self.res_dept_entry.config(state="readonly")
            self.res_ip_combo["values"] = []

    def _on_res_search(self):
        """Search for ranges and fill range combo based on HQ/Scope"""
        hq = self.res_hq_entry.get().strip()
        scope = self.res_scope_entry.get().strip()
        if not hq.isdigit() or not scope.isdigit():
            messagebox.showerror(get_safe_text(self.language, "error", "Error"), "HQ/Scope must be numbers")
            return
        cursor = self.conn.cursor()
        cursor.execute("SELECT range_prefix, cidr, department_name FROM ip_ranges WHERE hq_number=? AND scope_number=?", (hq, scope))
        ranges = cursor.fetchall()
        if not ranges:
            self.res_range_combo["values"] = []
            self.res_dept_entry.config(state="normal")
            self.res_dept_entry.delete(0, "end")
            self.res_dept_entry.config(state="readonly")
            messagebox.showinfo(get_safe_text(self.language, "error", "Error"), "No range found for this HQ/Scope")
            return
        self.res_range_combo["values"] = [f"{r[0]}/{r[1]}" for r in ranges]
        self._res_range_map = {f"{r[0]}/{r[1]}": r[2] for r in ranges}
        self.res_range_combo.current(0)
        self._on_res_range_selected()

    def _on_res_range_selected(self, event=None):
        """When a range is selected, fill department and reservable IPs"""
        sel = self.res_range_combo.get()
        dept = self._res_range_map.get(sel, "")
        self.res_dept_entry.config(state="normal")
        self.res_dept_entry.delete(0, "end")
        self.res_dept_entry.insert(0, dept)
        self.res_dept_entry.config(state="readonly")
        # Fill reservable IPs
        if not sel:
            return
        prefix, cidr = sel.split("/")
        cidr = int(cidr)
        start_ip_int = ip_to_int(prefix)
        end_ip_int = start_ip_int + (2 ** (32 - cidr)) - 1
        gateway_ip = start_ip_int + 1
        broadcast_ip = end_ip_int
        reservable_ips = []
        for ip_int in range(start_ip_int, end_ip_int + 1):
            if ip_int in (start_ip_int, gateway_ip, broadcast_ip):
                continue
            ip_str = self.int_to_ip(ip_int)
            reservable_ips.append(ip_str)
        # Remove already reserved
        hq = self.res_hq_entry.get().strip()
        scope = self.res_scope_entry.get().strip()
        cursor = self.conn.cursor()
        cursor.execute("SELECT ip_address FROM reserved_ips WHERE hq_number=? AND scope_number=?", (hq, scope))
        reserved = set(r[0] for r in cursor.fetchall())
        reservable_ips = [ip for ip in reservable_ips if ip not in reserved]
        self.res_ip_tree.delete(*self.res_ip_tree.get_children())
        for ip in reservable_ips:
            self.res_ip_tree.insert("", "end", values=(ip,))
        # Also update reserved table
        self._update_reserved_table(hq, scope)

    def _on_reserve_ip(self):
        """Reserve the selected IP"""
        try:
            # Check if reservation widgets exist
            if not hasattr(self, 'res_hq_entry') or not hasattr(self, 'res_scope_entry') or \
               not hasattr(self, 'res_ip_entry') or not hasattr(self, 'res_user_entry') or \
               not hasattr(self, 'res_natcode_entry') or not hasattr(self, 'res_dept_entry'):
                if hasattr(self, 'app') and self.app:
                    self.app.show_error_toast("فرم رزرو IP در دسترس نیست")
                else:
                    messagebox.showerror("خطا", "فرم رزرو IP در دسترس نیست")
                return
            
            hq = self.res_hq_entry.get().strip()
            scope = self.res_scope_entry.get().strip()
            ip = self.res_ip_entry.get().strip()
            username = self.res_user_entry.get().strip()
            natcode = self.res_natcode_entry.get().strip()
            dept = self.res_dept_entry.get().strip()
            
            if not (hq and scope and ip and username and natcode and dept):
                if hasattr(self, 'app') and self.app:
                    self.app.show_error_toast("تمام فیلدها الزامی هستند")
                else:
                    messagebox.showerror(get_safe_text(self.language, "error", "Error"), get_safe_text(self.language, "required_fields", "All fields required"))
                return
                
            if not natcode.isdigit() or len(natcode) != 10:
                if hasattr(self, 'app') and self.app:
                    self.app.show_error_toast("کد ملی باید 10 رقم باشد")
                else:
                    messagebox.showerror(get_safe_text(self.language, "error", "Error"), "National code must be 10 digits")
                return
                
            # Check if range combo exists
            if not hasattr(self, 'res_range_combo'):
                if hasattr(self, 'app') and self.app:
                    self.app.show_error_toast("محدوده IP انتخاب نشده است")
                else:
                    messagebox.showerror("خطا", "محدوده IP انتخاب نشده است")
                return
                
            # Check if IP is still reservable
            prefix, cidr = self.res_range_combo.get().split("/")
            cidr = int(cidr)
            start_ip_int = ip_to_int(prefix)
            end_ip_int = start_ip_int + (2 ** (32 - cidr)) - 1
            gateway_ip = start_ip_int + 1
            broadcast_ip = end_ip_int
            ip_int = ip_to_int(ip)
            
            if ip_int in (start_ip_int, gateway_ip, broadcast_ip):
                if hasattr(self, 'app') and self.app:
                    self.app.show_error_toast("این IP قابل رزرو نیست (شبکه، گیت‌وی، برودکست)")
                else:
                    messagebox.showerror(get_safe_text(self.language, "error", "Error"), "This IP cannot be reserved (Network, Gateway, Broadcast)")
                return
                
            cursor = self.conn.cursor()
            cursor.execute("SELECT 1 FROM reserved_ips WHERE ip_address=? AND hq_number=? AND scope_number=?", (ip, hq, scope))
            if cursor.fetchone():
                if hasattr(self, 'app') and self.app:
                    self.app.show_error_toast(f"IP {ip} قبلاً رزرو شده است")
                else:
                    messagebox.showerror(get_safe_text(self.language, "error", "Error"), get_safe_text(self.language, "ip_already_reserved", "IP already reserved").format(ip))
                return
                
            cursor.execute("INSERT INTO reserved_ips (hq_number, scope_number, ip_address, username, department, national_code) VALUES (?, ?, ?, ?, ?, ?)", (hq, scope, ip, username, dept, natcode))
            self.conn.commit()
            
            if hasattr(self, 'app') and self.app:
                self.app.show_success_toast("IP با موفقیت رزرو شد")  # Toast for successful IP reservation
            else:
                messagebox.showinfo(get_safe_text(self.language, "success", "Success"), get_safe_text(self.language, "ip_reserved", "IP reserved"))
                
            # Refresh the form
            if hasattr(self, '_on_res_range_selected'):
                self._on_res_range_selected()
                
            # Clear form fields
            if hasattr(self, 'res_ip_entry'):
                self.res_ip_entry.delete(0, "end")
            if hasattr(self, 'res_user_entry'):
                self.res_user_entry.delete(0, "end")
            if hasattr(self, 'res_natcode_entry'):
                self.res_natcode_entry.delete(0, "end")
                
        except Exception as e:
            error_msg = f"خطا در رزرو IP: {str(e)}"
            if hasattr(self, 'app') and self.app:
                self.app.show_error_toast(error_msg)
            else:
                messagebox.showerror("خطا", error_msg)

    def _update_reserved_table(self, hq, scope):
        """Update reserved IPs table for this HQ/Scope"""
        self.res_reserved_tree.delete(*self.res_reserved_tree.get_children())
        cursor = self.conn.cursor()
        cursor.execute("SELECT ip_address, username, national_code FROM reserved_ips WHERE hq_number=? AND scope_number=?", (hq, scope))
        for row in cursor.fetchall():
            self.res_reserved_tree.insert("", "end", values=row)

    def _create_define_tab(self):
        # افزودن تب جدید search بدون تداخل با تب‌های دیگر
        if not hasattr(self, 'search_tab_created'):
            self.search_tab_created = True
            self.search_tab = ttk.Frame(self.notebook)
            self.notebook.add(self.search_tab, text="search")
            self._create_search_tab()

    def _create_search_tab(self):
        # Remove previous widgets
        for widget in self.search_tab.winfo_children():
            widget.destroy()
        lang = self.language
        is_fa = lang == 'fa'
        # --- Area 1: IP Range Search ---
        area1 = ttk.LabelFrame(self.search_tab, text="IP Range Search")
        area1.pack(fill="x", padx=10, pady=(10, 5))
        ttk.Label(area1, text="HQ Number:").grid(row=0, column=0, sticky="w", pady=2)
        self.srch_hq_entry = ttk.Entry(area1, width=8)
        self.srch_hq_entry.grid(row=0, column=1, padx=5, pady=2)
        ttk.Label(area1, text="Scope Number:").grid(row=0, column=2, sticky="w", pady=2)
        self.srch_scope_entry = ttk.Entry(area1, width=8)
        self.srch_scope_entry.grid(row=0, column=3, padx=5, pady=2)
        ttk.Label(area1, text="Department:").grid(row=0, column=4, sticky="w", pady=2)
        self.srch_dept_entry = ttk.Entry(area1, width=12)
        self.srch_dept_entry.grid(row=0, column=5, padx=5, pady=2)
        ttk.Button(area1, text="Search", command=self._on_range_search).grid(row=0, column=6, padx=10)
        ttk.Button(area1, text="Export PDF", command=self._on_range_pdf).grid(row=0, column=7, padx=5)
        # Table 1
        frame1 = ttk.Frame(self.search_tab)
        frame1.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        columns1 = ("hq", "scope", "dept", "range", "cidr", "ips", "start", "end", "gateway", "broadcast", "network", "total_reserved")
        self.range_tree = ttk.Treeview(frame1, columns=columns1, show="headings", height=8)
        for col, txt in zip(columns1, ["HQ", "Scope", "Department", "IP Range", "CIDR", "IPs", "Start IP", "End IP", "Gateway", "Broadcast", "Network IP", "Total IP Reservations"]):
            self.range_tree.heading(col, text=txt)
            self.range_tree.column(col, width=100)
        scroll_y1 = ttk.Scrollbar(frame1, orient="vertical", command=self.range_tree.yview)
        scroll_x1 = ttk.Scrollbar(frame1, orient="horizontal", command=self.range_tree.xview)
        self.range_tree.configure(yscrollcommand=scroll_y1.set, xscrollcommand=scroll_x1.set)
        self.range_tree.grid(row=0, column=0, sticky="nsew")
        scroll_y1.grid(row=0, column=1, sticky="ns")
        scroll_x1.grid(row=1, column=0, sticky="ew")
        frame1.rowconfigure(0, weight=1)
        frame1.columnconfigure(0, weight=1)
        # --- Area 2: IP Search ---
        area2 = ttk.LabelFrame(self.search_tab, text="IP Search")
        area2.pack(fill="x", padx=10, pady=(0, 5))
        ttk.Label(area2, text="IP:").grid(row=0, column=0, sticky="w", pady=2)
        self.srch_ip_entry = ttk.Entry(area2, width=15)
        self.srch_ip_entry.grid(row=0, column=1, padx=5, pady=2)
        ttk.Button(area2, text="Search", command=self._on_ip_search).grid(row=0, column=2, padx=10)
        ttk.Button(area2, text="Export PDF", command=self._on_ip_pdf).grid(row=0, column=3, padx=5)
        # Table 2
        frame2 = ttk.Frame(self.search_tab)
        frame2.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        columns2 = ("hq", "scope", "dept", "range", "cidr", "start", "end", "gateway", "broadcast", "network", "status", "username", "national_code")
        self.ip_tree = ttk.Treeview(frame2, columns=columns2, show="headings", height=6)
        for col, txt in zip(columns2, ["HQ", "Scope", "Department", "IP Range", "CIDR", "Start IP", "End IP", "Gateway", "Broadcast", "Network IP", "Status", "Username", "National Code"]):
            self.ip_tree.heading(col, text=txt)
            self.ip_tree.column(col, width=100)
        scroll_y2 = ttk.Scrollbar(frame2, orient="vertical", command=self.ip_tree.yview)
        scroll_x2 = ttk.Scrollbar(frame2, orient="horizontal", command=self.ip_tree.xview)
        self.ip_tree.configure(yscrollcommand=scroll_y2.set, xscrollcommand=scroll_x2.set)
        self.ip_tree.grid(row=0, column=0, sticky="nsew")
        scroll_y2.grid(row=0, column=1, sticky="ns")
        scroll_x2.grid(row=1, column=0, sticky="ew")
        frame2.rowconfigure(0, weight=1)
        frame2.columnconfigure(0, weight=1)
        
    def _on_range_search(self):
        self.range_tree.delete(*self.range_tree.get_children())
        cursor = self.conn.cursor()
        query = "SELECT hq_number, scope_number, department_name, range_prefix, cidr, number_of_ips, start_ip, end_ip, gateway, broadcast FROM ip_ranges WHERE 1=1"
        params = []
        if self.srch_hq_entry.get().strip():
            query += " AND hq_number=?"
            params.append(self.srch_hq_entry.get().strip())
        if self.srch_scope_entry.get().strip():
            query += " AND scope_number=?"
            params.append(self.srch_scope_entry.get().strip())
        if self.srch_dept_entry.get().strip():
            query += " AND department_name LIKE ?"
            params.append(f"%{self.srch_dept_entry.get().strip()}%")
        cursor.execute(query, params)
        for row in cursor.fetchall():
            prefix, cidr = row[3], row[4]
            from ipaddress import ip_network
            net = ip_network(f"{prefix}/{cidr}", strict=False)
            network_ip = str(net.network_address)
            # Count total reservations for this range
            cursor2 = self.conn.cursor()
            cursor2.execute("SELECT COUNT(*) FROM reserved_ips WHERE hq_number=? AND scope_number=?", (row[0], row[1]))
            total_reserved = cursor2.fetchone()[0]
            self.range_tree.insert("", "end", values=row + (network_ip, total_reserved))
            
    def _on_range_pdf(self):
        from tkinter.filedialog import asksaveasfilename
        from reportlab.lib.pagesizes import landscape, A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
        from reportlab.lib import colors
        filename = asksaveasfilename(defaultextension='.pdf', filetypes=[('PDF files', '*.pdf')], initialfile='range_report.pdf', title='Export PDF')
        if not filename:
            return
        data = []
        headers = [self.range_tree.heading(col)['text'] for col in self.range_tree['columns']]
        data.append(headers)
        for item in self.range_tree.get_children():
            data.append(self.range_tree.item(item)['values'])
        doc = SimpleDocTemplate(filename, pagesize=landscape(A4))
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.grey),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0,0), (-1,0), 12),
            ('BACKGROUND', (0,1), (-1,-1), colors.beige),
            ('GRID', (0,0), (-1,-1), 1, colors.black),
        ]))
        doc.build([table])
        
    def _on_ip_search(self):
        self.ip_tree.delete(*self.ip_tree.get_children())
        ip_val = self.srch_ip_entry.get().strip()
        if not ip_val:
            return
        from ipaddress import ip_address, ip_network
        cursor = self.conn.cursor()
        cursor.execute("SELECT hq_number, scope_number, department_name, range_prefix, cidr, start_ip, end_ip, gateway, broadcast FROM ip_ranges")
        found = False
        for row in cursor.fetchall():
            prefix, cidr = row[3], row[4]
            net = ip_network(f"{prefix}/{cidr}", strict=False)
            try:
                if ip_address(ip_val) in net:
                    found = True
                    # Check reservation
                    cursor2 = self.conn.cursor()
                    cursor2.execute("SELECT username, national_code FROM reserved_ips WHERE ip_address=? AND hq_number=? AND scope_number=?", (ip_val, row[0], row[1]))
                    res = cursor2.fetchone()
                    status = "Reserved" if res else "Available"
                    username = res[0] if res else ""
                    natcode = res[1] if res else ""
                    network_ip = str(net.network_address)
                    self.ip_tree.insert("", "end", values=row + (network_ip, status, username, natcode))
            except Exception:
                continue
        if not found:
            # Optionally, show a message or leave table empty
            pass
            
    def _on_ip_pdf(self):
        from tkinter.filedialog import asksaveasfilename
        from reportlab.lib.pagesizes import landscape, A4
        from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
        from reportlab.lib import colors
        filename = asksaveasfilename(defaultextension='.pdf', filetypes=[('PDF files', '*.pdf')], initialfile='ip_search_report.pdf', title='Export PDF')
        if not filename:
            return
        data = []
        headers = [self.ip_tree.heading(col)['text'] for col in self.ip_tree['columns']]
        data.append(headers)
        for item in self.ip_tree.get_children():
            data.append(self.ip_tree.item(item)['values'])
        doc = SimpleDocTemplate(filename, pagesize=landscape(A4))
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.grey),
            ('TEXTCOLOR', (0,0), (-1,0), colors.whitesmoke),
            ('ALIGN', (0,0), (-1,-1), 'CENTER'),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0,0), (-1,0), 12),
            ('BACKGROUND', (0,1), (-1,-1), colors.beige),
            ('GRID', (0,0), (-1,-1), 1, colors.black),
        ]))
        doc.build([table])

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

    def _create_widgets(self):
        try:
            # مقداردهی اولیه امن حذف شد؛ فقط مقداردهی هنگام ساخت ویجت
            # ... existing code ...
            self.notebook = ttk.Notebook(self)
            self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
            # تغییر نام منوی اصلی (در صورت نمایش یا استفاده در جایی)
            self.notebook_name = "مدیریت IPها" if self.language == "fa" else "IP Management"

            # Tab 1: IP Range Management
            self.main_frame = ttk.Frame(self.notebook)
            self.notebook.add(self.main_frame, text="DEFINE IP RANGE")

            # Tab 2: IP Reservation
            self.reservation_frame = ttk.Frame(self.notebook)
            self.notebook.add(self.reservation_frame, text="رزرو IP" if self.language == "fa" else "IP RESERVATION")
            ttk.Label(self.reservation_frame, text="در این بخش فرم رزرو IP و جدول رزروها قرار خواهد گرفت.", font=self.custom_font).pack(pady=20)

            # Tab 3: Search
            self._create_define_tab()

            # Left frame for form
            left_frame = ttk.Frame(self.main_frame)
            left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
            
            # Form frame
            form_frame = ttk.LabelFrame(left_frame, text="فرم تعریف محدوده IP" if self.language == "fa" else "IP Range Form", padding=10)
            form_frame.pack(fill="x", pady=(0, 10))
            
            # Form fields
            ttk.Label(form_frame, text="شماره HQ:" if self.language == "fa" else "HQ Number:", font=self.custom_font).grid(row=0, column=0, sticky="w", pady=2)
            self.hq_number_entry = ttk.Entry(form_frame, font=self.custom_font)
            self.hq_number_entry.grid(row=0, column=1, sticky="ew", padx=(10, 0), pady=2)
            self.hq_number_entry.bind("<FocusIn>", lambda e: self._show_condition("hq"))
            self.hq_number_entry.bind("<FocusOut>", lambda e: self._clear_condition())
            
            ttk.Label(form_frame, text="شماره Scope:" if self.language == "fa" else "Scope Number:", font=self.custom_font).grid(row=1, column=0, sticky="w", pady=2)
            self.scope_number_entry = ttk.Entry(form_frame, font=self.custom_font)
            self.scope_number_entry.grid(row=1, column=1, sticky="ew", padx=(10, 0), pady=2)
            self.scope_number_entry.bind("<FocusIn>", lambda e: self._show_condition("scope"))
            self.scope_number_entry.bind("<FocusOut>", lambda e: self._clear_condition())
            
            ttk.Label(form_frame, text="نام دپارتمان:" if self.language == "fa" else "Department Name:", font=self.custom_font).grid(row=2, column=0, sticky="w", pady=2)
            self.department_name_entry = ttk.Entry(form_frame, font=self.custom_font)
            self.department_name_entry.grid(row=2, column=1, sticky="ew", padx=(10, 0), pady=2)
            self.department_name_entry.bind("<FocusIn>", lambda e: self._show_condition("dept"))
            self.department_name_entry.bind("<FocusOut>", lambda e: self._clear_condition())
            
            ttk.Label(form_frame, text="محدوده IP:" if self.language == "fa" else "IP Range:", font=self.custom_font).grid(row=3, column=0, sticky="w", pady=2)
            self.range_prefix_entry = ttk.Entry(form_frame, font=self.custom_font)
            self.range_prefix_entry.grid(row=3, column=1, sticky="ew", padx=(10, 0), pady=2)
            self.range_prefix_entry.bind("<FocusIn>", lambda e: self._show_condition("prefix"))
            self.range_prefix_entry.bind("<FocusOut>", lambda e: self._clear_condition())
            
            ttk.Label(form_frame, text="تعداد IP:" if self.language == "fa" else "Number of IPs:", font=self.custom_font).grid(row=4, column=0, sticky="w", pady=2)
            self.num_ips_entry = ttk.Entry(form_frame, font=self.custom_font)
            self.num_ips_entry.grid(row=4, column=1, sticky="ew", padx=(10, 0), pady=2)
            self.num_ips_entry.bind("<KeyRelease>", self._on_num_ips_change)
            self.num_ips_entry.bind("<FocusIn>", lambda e: self._show_condition("num_ips"))
            self.num_ips_entry.bind("<FocusOut>", lambda e: self._clear_condition())
            
            ttk.Label(form_frame, text="CIDR:" if self.language == "fa" else "CIDR:", font=self.custom_font).grid(row=5, column=0, sticky="w", pady=2)
            self.cidr_entry = ttk.Entry(form_frame, font=self.custom_font)
            self.cidr_entry.grid(row=5, column=1, sticky="ew", padx=(10, 0), pady=2)
            self.cidr_entry.bind("<KeyRelease>", self._on_cidr_change)
            self.cidr_entry.bind("<FocusIn>", lambda e: self._show_condition("cidr"))
            self.cidr_entry.bind("<FocusOut>", lambda e: self._clear_condition())
            
            # Condition label
            self.condition_label = ttk.Label(form_frame, text="", font=self.custom_font, foreground="blue")
            self.condition_label.grid(row=6, column=0, columnspan=2, sticky="w", pady=(5, 0))
            
            # Buttons frame
            buttons_frame = ttk.Frame(form_frame)
            buttons_frame.grid(row=7, column=0, columnspan=2, pady=10)
            
            self.submit_btn = ttk.Button(buttons_frame, text="ثبت" if self.language == "fa" else "Submit", command=self.submit, style="Accent.TButton")
            self.submit_btn.pack(side="left", padx=(0, 5))
            
            ttk.Button(buttons_frame, text="پاک کردن" if self.language == "fa" else "Clear", command=self.clear_form).pack(side="left", padx=5)
            
            ttk.Button(buttons_frame, text="حذف" if self.language == "fa" else "Delete", command=self.delete_ip_range).pack(side="left", padx=5)
            
            # Configure grid weights
            form_frame.columnconfigure(1, weight=1)
            
            # Right frame for tables
            right_frame = ttk.Frame(self.main_frame)
            right_frame.pack(side="right", fill="both", expand=True)
            
            # IP Ranges table
            ranges_frame = ttk.LabelFrame(right_frame, text="محدوده‌های IP" if self.language == "fa" else "IP Ranges", padding=10)
            ranges_frame.pack(fill="both", expand=True, pady=(0, 10))
            
            # Create treeview with scrollbars
            tree_frame = ttk.Frame(ranges_frame)
            tree_frame.pack(fill="both", expand=True)
            
            self.tree = ttk.Treeview(tree_frame, columns=("hq", "scope", "dept", "range", "cidr", "ips", "start", "end", "gateway", "broadcast", "reserved", "available"), show="headings", height=8)
            
            # Configure columns
            if self.language == "fa":
                self.tree.heading("hq", text="HQ")
                self.tree.heading("scope", text="Scope")
                self.tree.heading("dept", text="دپارتمان")
                self.tree.heading("range", text="محدوده IP")
                self.tree.heading("cidr", text="CIDR")
                self.tree.heading("ips", text="تعداد IP")
                self.tree.heading("start", text="شروع IP")
                self.tree.heading("end", text="پایان IP")
                self.tree.heading("gateway", text="Gateway")
                self.tree.heading("broadcast", text="Broadcast")
                self.tree.heading("reserved", text="رزرو شده")
                self.tree.heading("available", text="آزاد")
            else:
                self.tree.heading("hq", text="HQ")
                self.tree.heading("scope", text="Scope")
                self.tree.heading("dept", text="Department")
                self.tree.heading("range", text="IP Range")
                self.tree.heading("cidr", text="CIDR")
                self.tree.heading("ips", text="IPs")
                self.tree.heading("start", text="Start IP")
                self.tree.heading("end", text="End IP")
                self.tree.heading("gateway", text="Gateway")
                self.tree.heading("broadcast", text="Broadcast")
                self.tree.heading("reserved", text="Reserved")
                self.tree.heading("available", text="Available")
            
            # Set column widths
            self.tree.column("hq", width=50)
            self.tree.column("scope", width=50)
            self.tree.column("dept", width=80)
            self.tree.column("range", width=100)
            self.tree.column("cidr", width=50)
            self.tree.column("ips", width=60)
            self.tree.column("start", width=100)
            self.tree.column("end", width=100)
            self.tree.column("gateway", width=100)
            self.tree.column("broadcast", width=100)
            self.tree.column("reserved", width=80)
            self.tree.column("available", width=80)
            
            # Add scrollbars
            tree_scroll_y = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
            tree_scroll_x = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
            self.tree.configure(yscrollcommand=tree_scroll_y.set, xscrollcommand=tree_scroll_x.set)
            
            # Pack tree and scrollbars
            self.tree.grid(row=0, column=0, sticky="nsew")
            tree_scroll_y.grid(row=0, column=1, sticky="ns")
            tree_scroll_x.grid(row=1, column=0, sticky="ew")
            
            self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)
            
            # جدول نمایش IPهای رزرو شده (move to right_frame, below ranges_frame)
            reserved_frame = ttk.LabelFrame(right_frame, text="IPهای رزرو شده" if self.language == "fa" else "Reserved IPs", padding=10)
            reserved_frame.pack(fill="x", padx=10, pady=(0, 10))

            # Create frame for reserved tree and scrollbars
            reserved_tree_frame = ttk.Frame(reserved_frame)
            reserved_tree_frame.pack(fill="both", expand=True)

            reserved_columns = ("ip", "hq", "scope", "username", "department", "national_code", "reserved_at")
            self.reserved_tree = ttk.Treeview(reserved_tree_frame, columns=reserved_columns, show="headings", height=5)
            if self.language == "fa":
                self.reserved_tree.heading("ip", text="آدرس IP")
                self.reserved_tree.heading("hq", text="HQ")
                self.reserved_tree.heading("scope", text="Scope")
                self.reserved_tree.heading("username", text="نام کاربر")
                self.reserved_tree.heading("department", text="دپارتمان")
                self.reserved_tree.heading("national_code", text="کد ملی")
                self.reserved_tree.heading("reserved_at", text="تاریخ رزرو")
            else:
                self.reserved_tree.heading("ip", text="IP Address")
                self.reserved_tree.heading("hq", text="HQ")
                self.reserved_tree.heading("scope", text="Scope")
                self.reserved_tree.heading("username", text="Username")
                self.reserved_tree.heading("department", text="Department")
                self.reserved_tree.heading("national_code", text="National Code")
                self.reserved_tree.heading("reserved_at", text="Reserved At")
            self.reserved_tree.column("ip", width=120)
            self.reserved_tree.column("hq", width=50)
            self.reserved_tree.column("scope", width=50)
            self.reserved_tree.column("username", width=120)
            self.reserved_tree.column("department", width=100)
            self.reserved_tree.column("national_code", width=100)
            self.reserved_tree.column("reserved_at", width=140)
            
            # Add scrollbars for reserved tree
            reserved_scroll_y = ttk.Scrollbar(reserved_tree_frame, orient="vertical", command=self.reserved_tree.yview)
            reserved_scroll_x = ttk.Scrollbar(reserved_tree_frame, orient="horizontal", command=self.reserved_tree.xview)
            self.reserved_tree.configure(yscrollcommand=reserved_scroll_y.set, xscrollcommand=reserved_scroll_x.set)
            
            # Pack reserved tree and scrollbars
            self.reserved_tree.grid(row=0, column=0, sticky="nsew")
            reserved_scroll_y.grid(row=0, column=1, sticky="ns")
            reserved_scroll_x.grid(row=1, column=0, sticky="ew")
            
            # Configure grid weights for reserved tree frame
            reserved_tree_frame.grid_rowconfigure(0, weight=1)
            reserved_tree_frame.grid_columnconfigure(0, weight=1)
            
            # Bottom buttons frame
            bottom_buttons = ttk.Frame(right_frame)
            bottom_buttons.pack(fill="x", pady=(10, 0))
            
            ttk.Button(bottom_buttons, text="خروجی PDF" if self.language == "fa" else "Export PDF", command=self.export_pdf).pack(side="left", padx=(0, 5))
            ttk.Button(bottom_buttons, text="نمایش لاگ" if self.language == "fa" else "Show Log", command=self.show_log).pack(side="left", padx=5)
            ttk.Button(bottom_buttons, text="پشتیبان گیری" if self.language == "fa" else "Backup DB", command=self.backup_db).pack(side="left", padx=5)
            ttk.Button(bottom_buttons, text="بهینه سازی" if self.language == "fa" else "Optimize DB", command=self.optimize_db).pack(side="left", padx=5)
            
            # Load initial data
            self.load_ranges()
            self._create_reservation_tab()
        except Exception as e:
            current_func = inspect.currentframe().f_code.co_name
            log_error(
                error_logger,
                "unexpected_error",
                f"Unexpected error in {current_func}: {str(e)}",
                {
                    "module": __name__,
                    "function": current_func,
                    "traceback": traceback.format_exc()
                }
            )
            self.show_error("خطای غیرمنتظره رخ داد.")
            raise

    # افزودن تابع کمکی برای لاگ خطاهای فرم
    def log_form_error(self, msg, exc=None):
        try:
            with open('LOG/ip_range_entry_error.log', 'a', encoding='utf-8') as f:
                f.write(msg + '\n')
                if exc:
                    f.write(f'Exception type: {type(exc).__name__}\n')
                    f.write(f'Exception message: {exc}\n')
                    f.write(traceback.format_exc() + '\n')
        except Exception:
            pass

    def show_error(self, msg):
        messagebox.showerror("Error", msg)

    @staticmethod
    def ip_to_int(ip):
        parts = ip.split('.')
        return (int(parts[0]) << 24) + (int(parts[1]) << 16) + (int(parts[2]) << 8) + int(parts[3])