"""
Authentication System Migration Script

This script resets the database and initializes the admin user.
"""

import sqlite3
from auth_fixed import AuthSystem

def migrate_auth_system():
    """Migrate the authentication system by resetting the database"""
    db_path = 'db/encrypted_data_center.db'
    try:
        # Connect and delete existing data
        with sqlite3.connect(db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM secure_users")
            conn.commit()
            print("✅ Existing data in secure_users table deleted successfully.")
        
        # Initialize with admin user
        auth = AuthSystem(db_path)
        username = "admin"
        password = "Admin@123"
        user = auth.authenticate(username, password)
        print(f"✅ Admin user re-created and authenticated: {user['username']} (ID: {user['id']})")
    except sqlite3.Error as e:
        print(f"❌ DATABASE ERROR: {e}")
    except Exception as e:
        print(f"❌ ERROR: {e}")

if __name__ == "__main__":
    migrate_auth_system()