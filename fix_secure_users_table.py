import sqlite3

DB_PATH = 'db/encrypted_data_center.db'

def ensure_created_by_column():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(secure_users)")
    columns = [col[1] for col in cursor.fetchall()]
    if 'created_by' not in columns:
        print("Adding 'created_by' column to secure_users table...")
        cursor.execute("ALTER TABLE secure_users ADD COLUMN created_by TEXT DEFAULT 'system'")
        conn.commit()
        print("Column 'created_by' added successfully.")
    else:
        print("Column 'created_by' already exists.")
    conn.close()

if __name__ == "__main__":
    ensure_created_by_column()
