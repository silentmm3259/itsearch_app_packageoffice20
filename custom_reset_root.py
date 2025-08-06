"""
Custom Root Password Reset Script

This script resets the root user's password to the default value
and forces a password change on the next login.
"""

import sys
import logging
from root_management import RootManager, reset_root_password

def main():
    """Main function to reset the root password."""
    try:
        # Initialize the root manager
        manager = RootManager()
        
        # Reset the root password to the default
        success, message = manager.reset_root_password(
            new_password=None,  # Use default password
            force_change=True   # Force password change on next login
        )
        
        if success:
            print('\nعملیات با موفقیت انجام شد:')
            print('- نام کاربری: ROOT')
            print('- رمز عبور جدید: Root@1360')
            print('\nکاربر در ورود بعدی ملزم به تغییر رمز عبور خواهد بود.')
        else:
            print(f'\nخطا در تغییر رمز عبور: {message}')
            return 1
            
    except Exception as e:
        print(f'\nخطای غیرمنتظره: {str(e)}')
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
