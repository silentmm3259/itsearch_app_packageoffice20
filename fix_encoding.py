#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Fix encoding issues for Windows systems
"""

import os
import sys
import codecs

def fix_console_encoding():
    """Fix console encoding for Windows"""
    if sys.platform.startswith('win'):
        try:
            # Set console code page to UTF-8
            os.system('chcp 65001 > nul')
            
            # Reconfigure stdout and stderr
            if hasattr(sys.stdout, 'reconfigure'):
                sys.stdout.reconfigure(encoding='utf-8')
            if hasattr(sys.stderr, 'reconfigure'):
                sys.stderr.reconfigure(encoding='utf-8')
                
            print("✅ Console encoding fixed for Windows")
        except Exception as e:
            print(f"⚠️ Could not fix console encoding: {e}")

def create_utf8_log_handler(filename):
    """Create a UTF-8 compatible log handler"""
    import logging
    
    try:
        # Try to create with UTF-8 encoding
        handler = logging.FileHandler(filename, encoding='utf-8')
        return handler
    except Exception:
        # Fallback to default encoding
        handler = logging.FileHandler(filename)
        return handler

def setup_utf8_logging():
    """Setup UTF-8 compatible logging"""
    import logging
    
    # Create log directory
    log_dir = "LOG"
    os.makedirs(log_dir, exist_ok=True)
    
    # Setup basic logging with UTF-8 support
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            create_utf8_log_handler(os.path.join(log_dir, 'app.log')),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    print("✅ UTF-8 logging setup completed")

if __name__ == "__main__":
    print("🔧 Fixing encoding issues...")
    fix_console_encoding()
    setup_utf8_logging()
    print("✅ Encoding fixes applied") 