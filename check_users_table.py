import sqlite3

DB_PATH = 'db/encrypted_data_center.db'

def print_table_info():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(secure_users)")
    columns = cursor.fetchall()
    print("secure_users table columns:")
    for col in columns:
        print(f"- {col[1]}")
    conn.close()

if __name__ == "__main__":
    print_table_info()
