#!/usr/bin/env python
# -*- coding: utf-8 -*-

import os
import sys
import logging
from pathlib import Path

# Fix encoding issues for Windows
if sys.platform.startswith('win'):
    try:
        os.system('chcp 65001 > nul')
        if hasattr(sys.stdout, 'reconfigure'):
            sys.stdout.reconfigure(encoding='utf-8')
        if hasattr(sys.stderr, 'reconfigure'):
            sys.stderr.reconfigure(encoding='utf-8')
    except Exception:
        pass

from app_config import LOG_DIR, LOG_FILE, ERROR_LOG, setup_directories

# Configure logging before importing other modules
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

# Configure error logging
error_handler = logging.FileHandler(ERROR_LOG)
error_handler.setLevel(logging.ERROR)
error_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
logging.getLogger().addHandler(error_handler)

# Now import the main application
try:
    from itsearch import DataCenterApp
    import tkinter as tk
    from tkinter import messagebox
    
    def handle_exception(exc_type, exc_value, exc_traceback):
        """Global exception handler"""
        if issubclass(exc_type, KeyboardInterrupt):
            sys.__excepthook__(exc_type, exc_value, exc_traceback)
            return
            
        logging.critical("Uncaught exception", exc_info=(exc_type, exc_value, exc_traceback))
        messagebox.showerror(
            "خطای بحرانی",
            f"خطای بحرانی رخ داد. لطفاً فایل {ERROR_LOG} را بررسی کنید.\n\n{str(exc_value)}"
        )
    
    def main():
        """Main entry point for the application"""
        try:
            # Set up exception handling
            sys.excepthook = handle_exception
            
            # Initialize directories
            setup_directories()
            
            # Start the application
            root = tk.Tk()
            app = DataCenterApp(root)
            root.mainloop()
            
        except Exception as e:
            logging.exception("Fatal error in main")
            messagebox.showerror(
                "خطای راه‌اندازی",
                f"برنامه قادر به راه‌اندازی نیست. لطفاً فایل {ERROR_LOG} را بررسی کنید.\n\n{str(e)}"
            )
            return 1
        return 0

    if __name__ == "__main__":
        sys.exit(main())
        
except Exception as e:
    logging.exception("Critical error during initialization")
    print(f"Critical error: {str(e)}")
    print(f"Please check the log file at: {ERROR_LOG}")
    sys.exit(1)
