#!/usr/bin/env python3
"""
Check and fix database schema issues
"""

import sqlite3
import os

def check_database_schema():
    """Check and fix database schema issues"""
    print("=== CHECKING DATABASE SCHEMA ===")
    
    try:
        # Connect to database
        db_path = os.path.join('db', 'encrypted_data_center.db')
        if not os.path.exists(db_path):
            print(f"Database not found: {db_path}")
            return False
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Check if patch_panel column exists in rooms table
        cursor.execute("PRAGMA table_info(rooms)")
        columns = cursor.fetchall()
        
        print("Current rooms table columns:")
        for col in columns:
            print(f"  - {col[1]} ({col[2]})")
        
        # Check if patch_panel column exists
        patch_panel_exists = any(col[1] == 'patch_panel' for col in columns)
        
        if not patch_panel_exists:
            print("\n❌ patch_panel column missing. Adding it...")
            
            # Add patch_panel column
            cursor.execute("""
                ALTER TABLE rooms 
                ADD COLUMN patch_panel TEXT DEFAULT ''
            """)
            
            conn.commit()
            print("✅ patch_panel column added successfully")
            
            # Verify the column was added
            cursor.execute("PRAGMA table_info(rooms)")
            columns = cursor.fetchall()
            
            print("\nUpdated rooms table columns:")
            for col in columns:
                print(f"  - {col[1]} ({col[2]})")
        else:
            print("\n✅ patch_panel column already exists")
        
        # Check datacenters table
        print("\nChecking datacenters table...")
        cursor.execute("PRAGMA table_info(datacenters)")
        dc_columns = cursor.fetchall()
        
        print("Current datacenters table columns:")
        for col in dc_columns:
            print(f"  - {col[1]} ({col[2]})")
        
        # Check if required columns exist
        required_dc_columns = ['data_center_number', 'switch_number', 'rack_name']
        missing_dc_columns = []
        
        for col_name in required_dc_columns:
            if not any(col[1] == col_name for col in dc_columns):
                missing_dc_columns.append(col_name)
        
        if missing_dc_columns:
            print(f"\n❌ Missing columns in datacenters table: {missing_dc_columns}")
            print("Please check the datacenters table structure")
        else:
            print("\n✅ All required datacenters columns exist")
        
        conn.close()
        print("\n✅ Database schema check completed")
        return True
        
    except Exception as e:
        print(f"✗ Database schema check failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """Run the database schema check"""
    print("=" * 60)
    print("DATABASE SCHEMA CHECK")
    print("=" * 60)
    
    success = check_database_schema()
    
    print("=" * 60)
    if success:
        print("✅ Database schema check completed successfully!")
    else:
        print("✗ Database schema check failed.")
    
    return success

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1) 