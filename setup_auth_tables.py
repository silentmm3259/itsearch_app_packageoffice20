import sqlite3
import hashlib
import secrets

def create_auth_tables(db_path: str) -> bool:
    """Create authentication tables in the database"""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Create secure_users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS secure_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                role TEXT NOT NULL,
                is_active INTEGER DEFAULT 1,
                password_changed INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP
            )
        """)
        
        # Create user_sessions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                session_token TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP NOT NULL,
                FOREIGN KEY (user_id) REFERENCES secure_users (id)
            )
        """)
        
        # Create login_attempts table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS login_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                success INTEGER NOT NULL,
                attempt_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ip_address TEXT,
                user_agent TEXT
            )
        """)
        
        # Create security_logs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS security_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                action TEXT NOT NULL,
                details TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES secure_users (id)
            )
        """)
        
        # Create default users
        users = [
            ('ROOT', 'ROOT', 'root'),
            ('admin', 'Admin123!', 'admin')
        ]
        
        for username, password, role in users:
            salt = secrets.token_hex(32)
            hash_obj = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
            password_hash = hash_obj.hex()
            
            cursor.execute("""
                INSERT OR REPLACE INTO secure_users (username, password_hash, salt, role, is_active)
                VALUES (?, ?, ?, ?, 1)
            """, (username, password_hash, salt, role))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error creating tables: {e}")
        return False

def main():
    # Database path for the new version
    DB_PATH = 'db/encrypted_data_center.db'
    
    print("Creating authentication tables...")
    if create_auth_tables(DB_PATH):
        print("\nTables created successfully and default users added.")
        print("Default credentials:")
        print("- Username: ROOT, Password: ROOT")
        print("- Username: admin, Password: Admin123!")
    else:
        print("\nFailed to create tables. Please check the error message above.")

if __name__ == "__main__":
    main()
