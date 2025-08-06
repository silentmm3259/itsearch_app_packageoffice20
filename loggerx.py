import logging
import os
import sys
import traceback
from datetime import datetime

try:
    import tkinter.messagebox as messagebox
except ImportError:
    messagebox = None

LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs")
LOG_FILE = os.path.join(LOG_DIR, "app.log")

if not os.path.exists(LOG_DIR):
    os.makedirs(LOG_DIR)

# تنظیم logging مرکزی
logger = logging.getLogger("app")
logger.setLevel(logging.DEBUG)

# حذف همه handlerهای قبلی
for h in logger.handlers[:]:
    logger.removeHandler(h)

file_handler = logging.FileHandler(LOG_FILE, encoding='utf-8')
file_handler.setLevel(logging.DEBUG)
formatter = logging.Formatter("%(asctime)s - %(levelname)s - %(message)s")
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

stream_handler = logging.StreamHandler(sys.stdout)
stream_handler.setLevel(logging.INFO)
stream_handler.setFormatter(formatter)
logger.addHandler(stream_handler)

logger.propagate = False

def log_and_show(msg, level="info", details=None, show_type=None, title=None):
    """
    ثبت پیام در لاگ و نمایش آن با messagebox (در صورت وجود GUI)
    level: 'info', 'warning', 'error'
    show_type: 'info', 'warning', 'error' (برای تعیین نوع messagebox)
    """
    if details is None:
        details = {}
    msg_full = msg
    if details:
        msg_full += f" | Details: {details}"
    if level == "error":
        logger.error(msg_full)
        logger.error(traceback.format_exc())
    elif level == "warning":
        logger.warning(msg_full)
    else:
        logger.info(msg_full)
    # نمایش پیام در GUI
    if messagebox and show_type:
        if not title:
            title = "خطا" if show_type == 'error' else ("هشدار" if show_type == 'warning' else "اطلاع")
        try:
            if show_type == 'error':
                messagebox.showerror(title, msg)
            elif show_type == 'warning':
                messagebox.showwarning(title, msg)
            else:
                messagebox.showinfo(title, msg)
        except Exception as e:
            logger.error(f"Error showing messagebox: {e}")

def log_exception(msg, details=None):
    """
    ثبت خطا با traceback ��امل و نمایش پیام خطا
    """
    log_and_show(msg, level="error", details=details, show_type='error')

# استفاده نمونه:
# log_and_show("کاربر ایجاد شد", level="info", show_type='info')
# log_and_show("خطا در ثبت کاربر", level="error", show_type='error')
# log_exception("خطای غیرمنتظره")
