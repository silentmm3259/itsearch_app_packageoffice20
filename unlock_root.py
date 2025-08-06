"""
Unlock Root Account Script

This script unlocks the root user account and resets its password to the default value.
It also clears any failed login attempts and forces a password change on next login.
"""

import sys
import logging
from root_management import RootManager

def main():
    """Main function to unlock the root account and reset its password."""
    try:
        # Initialize the root manager
        manager = RootManager()
        
        # First, unlock the account
        success, message = manager.unlock_root_account()
        
        if not success:
            print(f"\nخطا در باز کردن قفل حساب: {message}")
            return 1
        
        # Then reset the password to default
        success, message = manager.reset_root_password(
            new_password=None,  # Use default password
            force_change=True   # Force password change on next login
        )
        
        if success:
            print("\nحساب کاربری ROOT با موفقیت بازنشانی شد:")
            print("- وضعیت فعال: بله")
            print("- نیاز به تغییر رمز: بله")
            print("\nمشخصات ورود جدید:")
            print("نام کاربری: ROOT")
            print("رمز عبور: Root@1360")
            print("\nتعداد دفعات تلاش ناموفق برای ورود بازنشانی شد.")
            print("\nکاربر در ورود بعدی ملزم به تغییر رمز عبور خواهد بود.")
        else:
            print(f"\nخطا در بازنشانی رمز عبور: {message}")
            return 1
            
    except Exception as e:
        print(f"\nخطای غیرمنتظره: {str(e)}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
