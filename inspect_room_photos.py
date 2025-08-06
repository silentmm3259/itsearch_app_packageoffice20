import sqlite3
import os

db_path = os.path.join('db', 'encrypted_data_center.db')
ids = [2, 11, 14]

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print(f"Inspecting rooms with IDs: {ids}\n")
print(f"{'ID':<5} {'Room':<8} {'Patch Panel':<20} {'Photo Path'}")
print('-'*60)

for id_ in ids:
    cursor.execute("SELECT id, room_number, patch_panel, photo_path FROM rooms WHERE id=?", (id_,))
    row = cursor.fetchone()
    if row:
        id_val, room, patch, photo = row
        exists = os.path.exists(photo) if photo else False
        print(f"{id_val:<5} {room:<8} {patch:<20} {photo} {'[EXISTS]' if exists else '[NOT FOUND]'}")
    else:
        print(f"ID {id_} not found.")

conn.close() 