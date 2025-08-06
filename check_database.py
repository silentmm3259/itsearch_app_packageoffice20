import sqlite3
import os

def check_database():
    db_path = 'db/encrypted_data_center.db'
    
    if not os.path.exists(db_path):
        print(f"Database file not found: {db_path}")
        return
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print("Tables in database:")
        for table in tables:
            print(f"  - {table[0]}")
        
        # Check if datacenters table exists
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='datacenters'")
        if cursor.fetchone():
            print("\nDatacenters table exists. Checking data...")
            
            # Check table structure
            cursor.execute("PRAGMA table_info(datacenters)")
            columns = cursor.fetchall()
            print("Table structure:")
            for col in columns:
                print(f"  {col[1]} ({col[2]})")
            
            # Check all data centers
            cursor.execute("SELECT * FROM datacenters")
            all_dc = cursor.fetchall()
            print(f"\nTotal data centers: {len(all_dc)}")
            
            # Check specific floor/corridor
            cursor.execute("SELECT * FROM datacenters WHERE floor = 4 AND corridor = 4")
            specific_dc = cursor.fetchall()
            print(f"Data centers for floor=4, corridor=4: {len(specific_dc)}")
            
            if specific_dc:
                print("Found records:")
                for dc in specific_dc:
                    print(f"  {dc}")
            else:
                print("No data centers found for floor=4, corridor=4")
                
                # Show what floor/corridor combinations exist
                cursor.execute("SELECT DISTINCT floor, corridor FROM datacenters")
                combinations = cursor.fetchall()
                print("\nAvailable floor/corridor combinations:")
                for floor, corridor in combinations:
                    print(f"  Floor: {floor}, Corridor: {corridor}")
        else:
            print("\nDatacenters table does not exist!")
            
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    check_database() 