#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Enhanced Backup System Core - هسته سیستم پشتیبان‌گیری پیشرفته

ویژگی‌ها:
- همه کاربران می‌توانند پشتیبان بگیرند
- فقط ROOT می‌تواند پشتیبان بازگردانی کند
- پشتیبانی از حالت‌های جایگزینی و ادغام
"""

import sqlite3
import json
import os
import zipfile
from datetime import datetime
from typing import Tuple, Dict, Any, List
import logging

class BackupSystemCore:
    """هسته سیستم پشتیبان‌گیری پیشرفته"""
    
    def __init__(self, db_path: str = 'db/encrypted_data_center.db'):
        self.db_path = db_path
        self.logger = self._setup_logger()
        
        # تعریف بخش‌های قابل پشتیبان‌گیری با کنترل دسترسی
        self.sections = {
            "HQ": {
                "tables": ["hq_info"],
                "name": "مراکز اصلی",
                "icon": "🏢",
                "access": ["root", "admin", "user"]
            },
            "ROOMS": {
                "tables": ["rooms"],
                "name": "اتاق‌ها",
                "icon": "🏠", 
                "access": ["root", "admin", "user"]
            },
            "IP_DATA": {
                "tables": ["ip_reservations", "ip_ranges"],
                "name": "آدرس‌های IP",
                "icon": "🌐",
                "access": ["root", "admin", "user"]
            },
            "USERS": {
                "tables": ["secure_users", "login_attempts"],
                "name": "کاربران سیستم",
                "icon": "👥",
                "access": ["root", "admin"]
            },
            "SECURITY": {
                "tables": ["security_logs"],
                "name": "لاگ‌های امنیتی",
                "icon": "🔒",
                "access": ["root"]
            }
        }
    
    def _setup_logger(self):
        """راه‌اندازی لاگر"""
        logger = logging.getLogger('backup_core')
        if not logger.handlers:
            os.makedirs('logs', exist_ok=True)
            handler = logging.FileHandler('logs/backup_system.log', encoding='utf-8')
            formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
            handler.setFormatter(formatter)
            logger.addHandler(handler)
            logger.setLevel(logging.INFO)
        return logger
    
    def get_accessible_sections(self, user_role: str) -> Dict[str, Any]:
        """دریافت بخش‌های قابل دسترسی برای کاربر"""
        accessible = {}
        for section_id, section_info in self.sections.items():
            if user_role in section_info["access"]:
                accessible[section_id] = section_info
        return accessible
    
    def create_backup(self, section_id: str, backup_path: str, 
                     user_role: str, username: str) -> Tuple[bool, str]:
        """ایجاد پشتیبان"""
        try:
            # بررسی دسترسی
            accessible = self.get_accessible_sections(user_role)
            if section_id not in accessible:
                return False, f"شما دسترسی به پشتیبان‌گیری از بخش {section_id} ندارید"
            
            section = self.sections[section_id]
            
            # استخراج داده‌ها
            data = self._extract_section_data(section["tables"])
            
            # ایجاد متادیتا
            metadata = {
                "section_id": section_id,
                "section_name": section["name"],
                "created_at": datetime.now().isoformat(),
                "created_by": username,
                "user_role": user_role,
                "tables": section["tables"],
                "total_records": sum(len(table_data) for table_data in data.values()),
                "backup_version": "2.0"
            }
            
            # ذخیره فایل پشتیبان
            if self._save_backup_file(backup_path, data, metadata):
                self.logger.info(f"Backup created: {section_id} by {username} ({user_role})")
                return True, f"پشتیبان بخش '{section['name']}' با موفقیت ایجاد شد"
            else:
                return False, "خطا در ایجاد فایل پشتیبان"
                
        except Exception as e:
            self.logger.error(f"Backup creation failed: {e}")
            return False, f"خطا در ایجاد پشتیبان: {str(e)}"
    
    def _extract_section_data(self, tables: List[str]) -> Dict[str, List[Dict]]:
        """استخراج داده‌ها از جداول"""
        data = {}
        
        try:
            conn = sqlite3.connect(self.db_path)
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            for table in tables:
                try:
                    # بررسی وجود جدول
                    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,))
                    if cursor.fetchone():
                        cursor.execute(f"SELECT * FROM {table}")
                        rows = cursor.fetchall()
                        data[table] = [dict(row) for row in rows]
                    else:
                        data[table] = []
                except sqlite3.Error as e:
                    self.logger.warning(f"Error extracting table {table}: {e}")
                    data[table] = []
            
            conn.close()
            return data
            
        except Exception as e:
            self.logger.error(f"Data extraction failed: {e}")
            return {}
    
    def _save_backup_file(self, path: str, data: Dict, metadata: Dict) -> bool:
        """ذخیره فایل پشتیبان"""
        try:
            with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                # ذخیره متادیتا
                zipf.writestr("metadata.json", 
                             json.dumps(metadata, ensure_ascii=False, indent=2))
                
                # ذخیره داده‌ها
                zipf.writestr("data.json",
                             json.dumps(data, ensure_ascii=False, indent=2))
            
            return True
            
        except Exception as e:
            self.logger.error(f"Backup file creation failed: {e}")
            return False
    
    def restore_backup(self, backup_path: str, restore_mode: str, username: str) -> Tuple[bool, str]:
        """بازگردانی پشتیبان (فقط ROOT)"""
        try:
            # بررسی دسترسی ROOT
            from core_auth_system import auth_system
            user_role = auth_system.get_user_role(username)
            
            if user_role != "root":
                return False, "فقط کاربر ROOT می‌تواند پشتیبان بازگردانی کند"
            
            # خواندن فایل پشتیبان
            data, metadata = self._read_backup_file(backup_path)
            if not data or not metadata:
                return False, "فایل پشتیبان نامعتبر یا خراب است"
            
            # بازگردانی بر اساس حالت
            if restore_mode == "replace":
                return self._restore_replace_mode(data, metadata, username)
            elif restore_mode == "merge":
                return self._restore_merge_mode(data, metadata, username)
            else:
                return False, "حالت بازگردانی نامعتبر است"
                
        except Exception as e:
            self.logger.error(f"Backup restore failed: {e}")
            return False, f"خطا در بازگردانی: {str(e)}"
    
    def _read_backup_file(self, path: str) -> Tuple[Dict, Dict]:
        """خواندن فایل پشتیبان"""
        try:
            with zipfile.ZipFile(path, 'r') as zipf:
                # خواندن متادیتا
                metadata = json.loads(zipf.read("metadata.json").decode('utf-8'))
                
                # خواندن داده‌ها
                data = json.loads(zipf.read("data.json").decode('utf-8'))
            
            return data, metadata
            
        except Exception as e:
            self.logger.error(f"Failed to read backup file: {e}")
            return {}, {}
    
    def _restore_replace_mode(self, data: Dict, metadata: Dict, username: str) -> Tuple[bool, str]:
        """بازگردانی در حالت جایگزینی (حذف و بارگذاری)"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # شروع تراکنش
            cursor.execute("BEGIN TRANSACTION")
            
            restored_tables = 0
            restored_records = 0
            
            for table_name, table_data in data.items():
                try:
                    # حذف داده‌های موجود
                    cursor.execute(f"DELETE FROM {table_name}")
                    
                    # درج داده‌های پشتیبان
                    if table_data:
                        columns = list(table_data[0].keys())
                        placeholders = ','.join(['?' for _ in columns])
                        query = f"INSERT INTO {table_name} ({','.join(columns)}) VALUES ({placeholders})"
                        
                        for record in table_data:
                            values = [record[col] for col in columns]
                            cursor.execute(query, values)
                        
                        restored_records += len(table_data)
                    
                    restored_tables += 1
                    
                except sqlite3.Error as e:
                    self.logger.warning(f"Error restoring table {table_name}: {e}")
                    continue
            
            # تایید تراکنش
            cursor.execute("COMMIT")
            conn.close()
            
            self.logger.info(f"Replace restore completed by {username}: {restored_tables} tables, {restored_records} records")
            return True, f"بازگردانی کامل: {restored_tables} جدول، {restored_records} رکورد"
            
        except Exception as e:
            # لغو تراکنش در صورت خطا
            try:
                cursor.execute("ROLLBACK")
                conn.close()
            except:
                pass
            
            self.logger.error(f"Replace restore failed: {e}")
            return False, f"خطا در بازگردانی جایگزینی: {str(e)}"
    
    def _restore_merge_mode(self, data: Dict, metadata: Dict, username: str) -> Tuple[bool, str]:
        """بازگردانی در حالت ادغام (اضافه کردن)"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # شروع تراکنش
            cursor.execute("BEGIN TRANSACTION")
            
            processed_tables = 0
            added_records = 0
            skipped_records = 0
            
            for table_name, table_data in data.items():
                if not table_data:
                    continue
                
                try:
                    # دریافت اطلاعات جدول
                    cursor.execute(f"PRAGMA table_info({table_name})")
                    table_info = cursor.fetchall()
                    primary_keys = [col[1] for col in table_info if col[5] == 1]
                    
                    for record in table_data:
                        try:
                            # بررسی وجود رکورد (بر اساس کلید اصلی)
                            if primary_keys:
                                where_conditions = []
                                where_values = []
                                
                                for pk in primary_keys:
                                    if pk in record:
                                        where_conditions.append(f"{pk} = ?")
                                        where_values.append(record[pk])
                                
                                if where_conditions:
                                    check_query = f"SELECT COUNT(*) FROM {table_name} WHERE {' AND '.join(where_conditions)}"
                                    cursor.execute(check_query, where_values)
                                    
                                    if cursor.fetchone()[0] > 0:
                                        skipped_records += 1
                                        continue
                            
                            # درج رکورد جدید
                            columns = list(record.keys())
                            placeholders = ','.join(['?' for _ in columns])
                            query = f"INSERT INTO {table_name} ({','.join(columns)}) VALUES ({placeholders})"
                            values = [record[col] for col in columns]
                            
                            cursor.execute(query, values)
                            added_records += 1
                            
                        except sqlite3.Error as e:
                            self.logger.warning(f"Error inserting record in {table_name}: {e}")
                            skipped_records += 1
                            continue
                    
                    processed_tables += 1
                    
                except sqlite3.Error as e:
                    self.logger.warning(f"Error processing table {table_name}: {e}")
                    continue
            
            # تایید تراکنش
            cursor.execute("COMMIT")
            conn.close()
            
            self.logger.info(f"Merge restore completed by {username}: {processed_tables} tables, {added_records} added, {skipped_records} skipped")
            return True, f"بازگردانی ادغامی: {processed_tables} جدول، {added_records} رکورد اضافه شد، {skipped_records} تکراری نادیده گرفته شد"
            
        except Exception as e:
            # لغو تراکنش در صورت خطا
            try:
                cursor.execute("ROLLBACK")
                conn.close()
            except:
                pass
            
            self.logger.error(f"Merge restore failed: {e}")
            return False, f"خطا در بازگردانی ادغامی: {str(e)}"
    
    def get_backup_info(self, backup_path: str) -> Dict[str, Any]:
        """دریافت اطلاعات فایل پشتیبان"""
        try:
            _, metadata = self._read_backup_file(backup_path)
            return metadata
        except Exception as e:
            self.logger.error(f"Failed to get backup info: {e}")
            return {}

# نمونه سیستم پشتیبان‌گیری
backup_system = BackupSystemCore()
