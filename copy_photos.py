#!/usr/bin/env python3
"""
Script to copy missing photos from old path to new path
"""

import sqlite3
import os
import shutil

def copy_missing_photos():
    """Copy missing photos from old path to new path"""
    print("=== COPYING MISSING PHOTOS ===")
    
    try:
        # Connect to database
        db_path = os.path.join('db', 'encrypted_data_center.db')
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Get all photo paths
        cursor.execute("SELECT id, room_number, photo_path FROM rooms WHERE photo_path IS NOT NULL AND photo_path != ''")
        rows = cursor.fetchall()
        
        print(f"Found {len(rows)} rooms with photo paths")
        
        # Create photos directory if it doesn't exist
        photos_dir = "photos"
        os.makedirs(photos_dir, exist_ok=True)
        
        copied_count = 0
        missing_count = 0
        
        for id_val, room, photo_path in rows:
            if photo_path and "D:\\phthon\\it8\\photos" in photo_path:
                # Extract filename
                filename = os.path.basename(photo_path)
                new_path = os.path.join(photos_dir, filename)
                
                # Check if file exists in old location
                if os.path.exists(photo_path):
                    # Check if already exists in new location
                    if not os.path.exists(new_path):
                        try:
                            shutil.copy2(photo_path, new_path)
                            print(f"✓ Copied: {filename}")
                            copied_count += 1
                        except Exception as e:
                            print(f"✗ Failed to copy {filename}: {e}")
                    else:
                        print(f"- Already exists: {filename}")
                else:
                    print(f"✗ Source not found: {photo_path}")
                    missing_count += 1
            elif photo_path and os.path.exists(photo_path):
                print(f"- Already in correct location: {photo_path}")
            elif photo_path:
                print(f"- Invalid path: {photo_path}")
        
        print(f"\n=== SUMMARY ===")
        print(f"Copied: {copied_count} files")
        print(f"Missing: {missing_count} files")
        
        conn.close()
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    copy_missing_photos() 