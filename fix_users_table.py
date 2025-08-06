import sqlite3

DB_PATH = 'db/encrypted_data_center.db'

def ensure_salt_column():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(users)")
    columns = [col[1] for col in cursor.fetchall()]
    if 'salt' not in columns:
        print("Adding 'salt' column to users table...")
        cursor.execute("ALTER TABLE users ADD COLUMN salt TEXT NOT NULL DEFAULT ''")
        conn.commit()
        print("Column 'salt' added successfully.")
    else:
        print("Column 'salt' already exists.")
    conn.close()

if __name__ == "__main__":
    ensure_salt_column()
