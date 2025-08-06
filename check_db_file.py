#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Check Database File

This script checks if the database file exists and is accessible.
"""

import os
import sqlite3

def main():
    """Main function"""
    db_path = 'db/encrypted_data_center.db'
    
    # Check if database file exists
    print(f"Checking database file: {os.path.abspath(db_path)}")
    if not os.path.exists(db_path):
        print("Error: Database file does not exist!")
        return
    
    # Check file size
    file_size = os.path.getsize(db_path)
    print(f"Database size: {file_size} bytes")
    
    # Try to connect to the database
    print("\nAttempting to connect to the database...")
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        print("Successfully connected to the database!")
        
        # Get SQLite version
        cursor.execute("SELECT sqlite_version()")
        print(f"SQLite version: {cursor.fetchone()[0]}")
        
        # List all tables
        print("\nListing all tables:")
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        
        if not tables:
            print("No tables found in the database.")
        else:
            print("\nTables in the database:")
            for table in tables:
                print(f"- {table[0]}")
            
            # Show structure of secure_users table if it exists
            if any('secure_users' in table for table in tables):
                print("\nStructure of secure_users table:")
                cursor.execute("PRAGMA table_info(secure_users)")
                columns = cursor.fetchall()
                for col in columns:
                    print(f"- {col[1]} ({col[2]})")
                
                # Show user count
                cursor.execute("SELECT COUNT(*) FROM secure_users")
                count = cursor.fetchone()[0]
                print(f"\nNumber of users: {count}")
                
                # Show sample users
                if count > 0:
                    print("\nSample users (first 3):")
                    cursor.execute("SELECT id, username, role, is_active FROM secure_users LIMIT 3")
                    for row in cursor.fetchall():
                        print(f"- ID: {row[0]}, Username: {row[1]}, Role: {row[2]}, Active: {bool(row[3])}")
        
    except sqlite3.Error as e:
        print(f"Error accessing database: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    main()
