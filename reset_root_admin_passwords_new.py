import sqlite3
import hashlib
import secrets

def reset_password(username: str, password: str, db_path: str) -> bool:
    """Reset password for a user in the database"""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Generate salt and hash for the new password
        salt = secrets.token_hex(32)
        hash_obj = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
        password_hash = hash_obj.hex()
        
        # Update the password in the database
        cursor.execute("""
            UPDATE secure_users 
            SET password_hash = ?, salt = ?, password_changed = 0 
            WHERE username = ?
        """, (password_hash, salt, username))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error resetting password: {e}")
        return False

def main():
    # Database path for the new version
    DB_PATH = 'db/encrypted_data_center.db'
    
    # Reset passwords for both root and admin users
    print("Resetting ROOT password...")
    if reset_password('ROOT', 'ROOT', DB_PATH):
        print("ROOT password reset successfully")
    
    print("\nResetting admin password...")
    if reset_password('admin', 'Admin123!', DB_PATH):
        print("admin password reset successfully")
    
    print("\nPassword reset process completed. Users will be forced to change password on next login.")

if __name__ == "__main__":
    main()
