#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Simple Database Check

This script checks the database connection and lists all tables.
"""

import sqlite3
import os

def main():
    """Main function"""
    db_path = 'db/encrypted_data_center.db'
    
    # Check if database file exists
    if not os.path.exists(db_path):
        print(f"Error: Database file not found at {db_path}")
        return
    
    try:
        # Connect to the database
        print(f"Connecting to database: {db_path}")
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # List all tables
        print("\nTables in the database:")
        print("-" * 40)
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        if not tables:
            print("No tables found in the database.")
            return
            
        for table in tables:
            table_name = table[0]
            print(f"\nTable: {table_name}")
            print("-" * 40)
            
            # Get column info
            try:
                cursor.execute(f"PRAGMA table_info({table_name})")
                columns = cursor.fetchall()
                
                print("Columns:")
                for col in columns:
                    print(f"  {col[1]} ({col[2]})")
                
                # Get row count
                cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
                count = cursor.fetchone()[0]
                print(f"\nRows: {count}")
                
                # Show first few rows if table is not empty
                if count > 0:
                    print("\nFirst 3 rows:")
                    cursor.execute(f"SELECT * FROM {table_name} LIMIT 3")
                    for row in cursor.fetchall():
                        print(f"  {row}")
                        
            except sqlite3.Error as e:
                print(f"  Error reading table: {e}")
                
    except sqlite3.Error as e:
        print(f"Database error: {e}")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    main()
