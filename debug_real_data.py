#!/usr/bin/env python3
"""
Debug script to inspect real database data
"""

import sqlite3
import os

def debug_real_data():
    """Debug the real database data"""
    print("=== DEBUGGING REAL DATABASE DATA ===")
    
    try:
        # Connect to the real database
        db_path = os.path.join('db', 'encrypted_data_center.db')
        if not os.path.exists(db_path):
            print(f"Database not found: {db_path}")
            return
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get all rooms with their data
        cursor.execute("""
            SELECT id, room_number, switch_number, port_number, data_center_number,
                   corridor, floor, patch_panel, photo_path
            FROM rooms
            ORDER BY id
        """)
        
        rows = cursor.fetchall()
        print(f"Total rooms in database: {len(rows)}")
        print()
        
        # Check specific problematic IDs
        problematic_ids = [2, 11, 14]
        print("=== PROBLEMATIC IDs ===")
        for id_ in problematic_ids:
            cursor.execute("""
                SELECT id, room_number, patch_panel, photo_path
                FROM rooms WHERE id = ?
            """, (id_,))
            row = cursor.fetchone()
            if row:
                id_val, room, patch, photo = row
                print(f"ID {id_val}:")
                print(f"  Room: {room}")
                print(f"  Patch Panel: {patch}")
                print(f"  Photo Path: {photo}")
                
                if photo:
                    exists = os.path.exists(photo)
                    print(f"  File exists: {exists}")
                    
                    # Check if it's an old path
                    if "D:\\phthon\\it8\\photos" in photo:
                        filename = os.path.basename(photo)
                        corrected_path = os.path.join("photos", filename)
                        corrected_exists = os.path.exists(corrected_path)
                        print(f"  Corrected path: {corrected_path}")
                        print(f"  Corrected exists: {corrected_exists}")
                else:
                    print(f"  Photo path is empty or None")
                print()
            else:
                print(f"ID {id_} not found in database")
                print()
        
        # Check a few more random IDs
        print("=== SAMPLE OF OTHER IDs ===")
        for i in range(min(5, len(rows))):
            row = rows[i]
            id_val, room, switch, port, dc, corridor, floor, patch, photo = row
            print(f"ID {id_val}: Room {room}, Photo: {photo}")
            if photo:
                exists = os.path.exists(photo)
                print(f"  File exists: {exists}")
        print()
        
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_real_data() 