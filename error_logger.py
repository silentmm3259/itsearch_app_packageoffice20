#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Error and Message Logging System

سیستم ثبت خطاها و پیام‌های نمایش داده شده به کاربر
برای بررسی و رفع مشکلات برنامه
"""

import logging
import json
import traceback
import sys
from datetime import datetime
from typing import Dict, Any, Optional, List
from pathlib import Path
import threading
from dataclasses import dataclass, asdict
from enum import Enum

class MessageType(Enum):
    """انواع پیام‌ها"""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"
    SUCCESS = "success"
    CRITICAL = "critical"
    USER_ACTION = "user_action"
    SYSTEM_EVENT = "system_event"

class ErrorSeverity(Enum):
    """سطح شدت خطا"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

@dataclass
class ErrorLogEntry:
    """ساختار ورودی لاگ خطا"""
    timestamp: str
    message_type: str
    severity: str
    title: str
    message: str
    component: str
    user: Optional[str] = None
    function_name: Optional[str] = None
    line_number: Optional[int] = None
    file_name: Optional[str] = None
    stack_trace: Optional[str] = None
    user_action: Optional[str] = None
    context: Optional[Dict[str, Any]] = None
    session_id: Optional[str] = None
    error_code: Optional[str] = None

class ErrorLogger:
    """سیستم ثبت خطاها و پیام‌های کاربری"""
    
    def __init__(self, log_dir: str = "logs"):
        """راه‌اندازی سیستم لاگ"""
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)
        
        # ایجاد logger های مختلف
        self.error_logger = self._setup_logger("error_tracker", "error_tracker.log")
        self.user_message_logger = self._setup_logger("user_messages", "user_messages.log")
        self.system_event_logger = self._setup_logger("system_events", "system_events.log")
        self.debug_logger = self._setup_logger("debug_info", "debug_info.log")
        
        # شمارنده خطاها
        self.error_counts = {
            "total": 0,
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0
        }
        
        # قفل برای thread safety
        self._lock = threading.Lock()
        
        # لیست خطاهای اخیر (برای نمایش سریع)
        self.recent_errors: List[ErrorLogEntry] = []
        self.max_recent_errors = 100
        
    def _setup_logger(self, name: str, filename: str) -> logging.Logger:
        """راه‌اندازی logger"""
        logger = logging.getLogger(name)
        logger.setLevel(logging.DEBUG)
        
        # حذف handler های قبلی
        for handler in logger.handlers[:]:
            logger.removeHandler(handler)
        
        # File handler with UTF-8 encoding
        try:
            file_handler = logging.FileHandler(
                self.log_dir / filename, 
                encoding='utf-8'
            )
        except Exception:
            # Fallback for systems that don't support UTF-8 encoding parameter
            file_handler = logging.FileHandler(
                self.log_dir / filename
            )
        file_handler.setLevel(logging.DEBUG)
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
        
        return logger
    
    def _get_caller_info(self) -> tuple:
        """دریافت اطلاعات فراخوان‌کننده"""
        frame = sys._getframe(3)  # برگشت به فراخوان‌کننده اصلی
        return (
            frame.f_code.co_name,
            frame.f_lineno,
            frame.f_code.co_filename.split('\\')[-1]
        )
    
    def log_error(self, 
                  title: str, 
                  message: str, 
                  severity: ErrorSeverity = ErrorSeverity.MEDIUM,
                  component: str = "unknown",
                  user: str = None,
                  context: Dict[str, Any] = None,
                  error_code: str = None,
                  include_stack: bool = True) -> str:
        """ثبت خطا"""
        
        with self._lock:
            # دریافت اطلاعات فراخوان‌کننده
            func_name, line_num, file_name = self._get_caller_info()
            
            # ایجاد ورودی لاگ
            entry = ErrorLogEntry(
                timestamp=datetime.now().isoformat(),
                message_type=MessageType.ERROR.value,
                severity=severity.value,
                title=title,
                message=message,
                component=component,
                user=user,
                function_name=func_name,
                line_number=line_num,
                file_name=file_name,
                stack_trace=traceback.format_exc() if include_stack else None,
                context=context,
                error_code=error_code
            )
            
            # ثبت در لاگ
            log_message = json.dumps(asdict(entry), ensure_ascii=False, indent=2)
            self.error_logger.error(log_message)
            
            # به‌روزرسانی شمارنده‌ها
            self.error_counts["total"] += 1
            self.error_counts[severity.value] += 1
            
            # اضافه کردن به لیست خطاهای اخیر
            self.recent_errors.append(entry)
            if len(self.recent_errors) > self.max_recent_errors:
                self.recent_errors.pop(0)
            
            return entry.timestamp
    
    def log_user_message(self, 
                        title: str, 
                        message: str, 
                        message_type: MessageType = MessageType.INFO,
                        user: str = None,
                        user_action: str = None,
                        context: Dict[str, Any] = None) -> str:
        """ثبت پیام نمایش داده شده به کاربر"""
        
        with self._lock:
            func_name, line_num, file_name = self._get_caller_info()
            
            entry = ErrorLogEntry(
                timestamp=datetime.now().isoformat(),
                message_type=message_type.value,
                severity="info",
                title=title,
                message=message,
                component="ui",
                user=user,
                function_name=func_name,
                line_number=line_num,
                file_name=file_name,
                user_action=user_action,
                context=context
            )
            
            log_message = json.dumps(asdict(entry), ensure_ascii=False, indent=2)
            self.user_message_logger.info(log_message)
            
            return entry.timestamp
    
    def log_system_event(self, 
                        event: str, 
                        details: Dict[str, Any] = None,
                        component: str = "system",
                        user: str = None) -> str:
        """ثبت رویداد سیستم"""
        
        with self._lock:
            func_name, line_num, file_name = self._get_caller_info()
            
            entry = ErrorLogEntry(
                timestamp=datetime.now().isoformat(),
                message_type=MessageType.SYSTEM_EVENT.value,
                severity="info",
                title="System Event",
                message=event,
                component=component,
                user=user,
                function_name=func_name,
                line_number=line_num,
                file_name=file_name,
                context=details
            )
            
            log_message = json.dumps(asdict(entry), ensure_ascii=False, indent=2)
            self.system_event_logger.info(log_message)
            
            return entry.timestamp
    
    def log_debug(self, 
                  message: str, 
                  context: Dict[str, Any] = None,
                  component: str = "debug") -> str:
        """ثبت اطلاعات debug"""
        
        with self._lock:
            func_name, line_num, file_name = self._get_caller_info()
            
            entry = ErrorLogEntry(
                timestamp=datetime.now().isoformat(),
                message_type="debug",
                severity="info",
                title="Debug Info",
                message=message,
                component=component,
                function_name=func_name,
                line_number=line_num,
                file_name=file_name,
                context=context
            )
            
            log_message = json.dumps(asdict(entry), ensure_ascii=False, indent=2)
            self.debug_logger.debug(log_message)
            
            return entry.timestamp
    
    def get_error_summary(self) -> Dict[str, Any]:
        """دریافت خلاصه خطاها"""
        with self._lock:
            return {
                "total_errors": self.error_counts["total"],
                "critical_errors": self.error_counts["critical"],
                "high_priority_errors": self.error_counts["high"],
                "medium_priority_errors": self.error_counts["medium"],
                "low_priority_errors": self.error_counts["low"],
                "recent_errors_count": len(self.recent_errors),
                "last_error_time": self.recent_errors[-1].timestamp if self.recent_errors else None
            }
    
    def get_recent_errors(self, count: int = 10) -> List[Dict[str, Any]]:
        """دریافت خطاهای اخیر"""
        with self._lock:
            recent = self.recent_errors[-count:] if self.recent_errors else []
            return [asdict(error) for error in recent]
    
    def search_errors(self, 
                     keyword: str = None,
                     component: str = None,
                     severity: str = None,
                     user: str = None,
                     start_time: str = None,
                     end_time: str = None) -> List[Dict[str, Any]]:
        """جستجو در خطاها"""
        with self._lock:
            results = []
            for error in self.recent_errors:
                # فیلتر بر اساس معیارها
                if keyword and keyword.lower() not in error.message.lower():
                    continue
                if component and error.component != component:
                    continue
                if severity and error.severity != severity:
                    continue
                if user and error.user != user:
                    continue
                if start_time and error.timestamp < start_time:
                    continue
                if end_time and error.timestamp > end_time:
                    continue
                
                results.append(asdict(error))
            
            return results
    
    def generate_error_report(self, output_file: str = None) -> str:
        """تولید گزارش خطاها"""
        if not output_file:
            output_file = self.log_dir / f"error_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("گزارش خطاهای سیستم\n")
            f.write("=" * 50 + "\n\n")
            f.write(f"تاریخ تولید گزارش: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            
            # خلاصه خطاها
            summary = self.get_error_summary()
            f.write("خلاصه خطاها:\n")
            f.write(f"- تعداد کل خطاها: {summary['total_errors']}\n")
            f.write(f"- خطاهای بحرانی: {summary['critical_errors']}\n")
            f.write(f"- خطاهای مهم: {summary['high_priority_errors']}\n")
            f.write(f"- خطاهای متوسط: {summary['medium_priority_errors']}\n")
            f.write(f"- خطاهای کم اهمیت: {summary['low_priority_errors']}\n\n")
            
            # خطاهای اخیر
            f.write("خطاهای اخیر:\n")
            f.write("-" * 30 + "\n")
            for error in self.get_recent_errors(20):
                f.write(f"زمان: {error['timestamp']}\n")
                f.write(f"عنوان: {error['title']}\n")
                f.write(f"پیام: {error['message']}\n")
                f.write(f"شدت: {error['severity']}\n")
                f.write(f"کامپوننت: {error['component']}\n")
                if error['user']:
                    f.write(f"کاربر: {error['user']}\n")
                f.write("-" * 30 + "\n")
        
        return str(output_file)

# نمونه سراسری
error_logger = ErrorLogger()

# توابع کمکی برای استفاده آسان
def log_error(title: str, message: str, severity: ErrorSeverity = ErrorSeverity.MEDIUM, **kwargs):
    """تابع کمکی برای ثبت خطا"""
    return error_logger.log_error(title, message, severity, **kwargs)

def log_user_message(title: str, message: str, message_type: MessageType = MessageType.INFO, **kwargs):
    """تابع کمکی برای ثبت پیام کاربر"""
    return error_logger.log_user_message(title, message, message_type, **kwargs)

def log_system_event(event: str, **kwargs):
    """تابع کمکی برای ثبت رویداد سیستم"""
    return error_logger.log_system_event(event, **kwargs)

def log_debug(message: str, **kwargs):
    """تابع کمکی برای ثبت debug"""
    return error_logger.log_debug(message, **kwargs)

def get_error_summary():
    """دریافت خلاصه خطاها"""
    return error_logger.get_error_summary()

def generate_error_report():
    """تولید گزارش خطاها"""
    return error_logger.generate_error_report()
