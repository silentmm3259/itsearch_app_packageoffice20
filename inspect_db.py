#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Database Inspection Script

This script inspects the database schema and contents for debugging purposes.
"""

import sqlite3
import sys

def print_table_info(cursor, table_name):
    """Print table structure and sample data"""
    try:
        # Get table info
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        
        if not columns:
            print(f"Table {table_name} does not exist or has no columns.")
            return
        
        print(f"\nTable: {table_name}")
        print("-" * 80)
        
        # Print column information
        print("Columns:")
        for col in columns:
            print(f"  {col['name']} ({col['type']}) - PK: {col['pk']}, Not Null: {bool(col['notnull'])}")
        
        # Get sample data
        try:
            cursor.execute(f"SELECT * FROM {table_name} LIMIT 5")
            rows = cursor.fetchall()
            
            if rows:
                print("\nSample Data:")
                # Print header
                print("  " + " | ".join([col['name'] for col in columns]))
                print("  " + "-" * (sum(len(col['name']) for col in columns) + 3 * (len(columns) - 1)))
                
                # Print rows
                for row in rows:
                    values = []
                    for i, col in enumerate(columns):
                        val = row[i]
                        if col['name'] in ('password_hash', 'salt'):
                            val = '*** hashed ***' if val else 'NULL'
                        elif val is None:
                            val = 'NULL'
                        values.append(str(val))
                    print("  " + " | ".join(values))
            else:
                print("\nNo data in table.")
                
        except sqlite3.Error as e:
            print(f"\nError reading data: {e}")
            
    except sqlite3.Error as e:
        print(f"Error getting table info: {e}")

def main():
    """Main function"""
    db_path = 'db/encrypted_data_center.db'
    
    try:
        # Connect to the database
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        # Get list of all tables
        cursor.execute("""
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)
        tables = cursor.fetchall()
        
        if not tables:
            print("No tables found in the database.")
            return
        
        print(f"Database: {db_path}")
        print("=" * 80)
        
        # Print info for each table
        for table in tables:
            print_table_info(cursor, table['name'])
        
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    main()
