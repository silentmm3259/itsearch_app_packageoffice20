#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Main entry point for the IT Search application

This module initializes the application and starts the main window.
"""

import os
import sys
import logging
import tkinter as tk
from tkinter import messagebox
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Import core modules
from src.core.config import config, logger
from src.core.database import db_manager

def handle_exception(exc_type, exc_value, exc_traceback):
    """Global exception handler"""
    if issubclass(exc_type, KeyboardInterrupt):
        sys.__excepthook__(exc_type, exc_value, exc_traceback)
        return
        
    logger.critical("Uncaught exception", exc_info=(exc_type, exc_value, exc_traceback))
    messagebox.showerror(
        "خطای بحرانی",
        f"خطای بحرانی رخ داد. لطفاً فایل {config.log_dir / 'error.log'} را بررسی کنید.\n\n{str(exc_value)}"
    )

def setup_application():
    """Setup application environment"""
    try:
        # Initialize database
        logger.info("Initializing database...")
        db_stats = db_manager.get_database_stats()
        logger.info(f"Database initialized: {db_stats}")
        
        # Setup default users
        from src.core.setup_default_users import setup_default_users
        setup_default_users()
        
        # Log application startup
        logger.info("Application startup completed successfully")
        return True
        
    except Exception as e:
        logger.error(f"Application setup failed: {e}")
        return False

def main():
    """Main entry point for the application"""
    try:
        # Set up exception handling
        sys.excepthook = handle_exception
        
        # Setup application
        if not setup_application():
            messagebox.showerror(
                "خطای راه‌اندازی",
                "برنامه قادر به راه‌اندازی نیست. لطفاً فایل لاگ را بررسی کنید."
            )
            return 1
        
        # Import and start the main application
        # For now, we'll import the old itsearch module
        # Later we'll create a new main application class
        from itsearch import DataCenterApp
        
        # Start the application
        root = tk.Tk()
        app = DataCenterApp(root)
        root.mainloop()
        
        logger.info("Application shutdown completed")
        return 0
        
    except Exception as e:
        logger.exception("Fatal error in main")
        messagebox.showerror(
            "خطای راه‌اندازی",
            f"برنامه قادر به راه‌اندازی نیست. لطفاً فایل {config.log_dir / 'error.log'} را بررسی کنید.\n\n{str(e)}"
        )
        return 1

if __name__ == "__main__":
    sys.exit(main()) 