import sqlite3
import os

def check_tables(db_path):
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get list of tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = cursor.fetchall()
        print("Tables in database:")
        for table in tables:
            print(f"\nTable: {table[0]}")
            # Get table info
            try:
                cursor.execute(f"PRAGMA table_info({table[0]});")
                columns = cursor.fetchall()
                print("Columns:")
                for col in columns:
                    print(f"  {col[1]} ({col[2]})")
            except sqlite3.Error as e:
                print(f"  Could not get info for table {table[0]}: {e}")
        
        conn.close()
    except Exception as e:
        print(f"Error checking database: {e}")

if __name__ == "__main__":
    db_path = os.path.join("db", "encrypted_data_center.db")
    print(f"Checking database: {os.path.abspath(db_path)}")
    check_tables(db_path)
