#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Direct SQL Query Script

This script runs direct SQL queries to inspect the database.
"""

import sqlite3
import sys

def run_query(query, params=()):
    """Run a SQL query and print the results"""
    try:
        conn = sqlite3.connect('db/encrypted_data_center.db')
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        print(f"\nRunning query: {query}")
        print("-" * 80)
        
        cursor.execute(query, params)
        
        # Get column names
        columns = [description[0] for description in cursor.description] if cursor.description else []
        
        # Print results
        if columns:
            # Print header
            print(" | ".join(columns))
            print("-" * (sum(len(col) for col in columns) + 3 * (len(columns) - 1)))
            
            # Print rows
            for row in cursor.fetchall():
                print(" | ".join(str(row[col]) if row[col] is not None else "NULL" for col in columns))
        else:
            # For queries that don't return results (e.g., UPDATE, INSERT)
            print(f"Query executed successfully. Rows affected: {cursor.rowcount}")
        
    except sqlite3.Error as e:
        print(f"Error: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

def main():
    """Main function"""
    # Show table structure
    run_query("SELECT name, sql FROM sqlite_master WHERE type='table' AND name='secure_users'")
    
    # Show columns in secure_users
    run_query("PRAGMA table_info(secure_users)")
    
    # Show all users
    run_query("SELECT id, username, role, is_active, password_changed, failed_attempts, locked_until FROM secure_users")
    
    # Show first user with all fields
    run_query("SELECT * FROM secure_users LIMIT 1")

if __name__ == "__main__":
    main()
