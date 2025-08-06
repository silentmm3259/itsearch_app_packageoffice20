
import sqlite3
import bcrypt

db_path = '../db/encrypted_data_center.db'
password = 'rootpass'

# Hash password with bcrypt
salt = bcrypt.gensalt()
hashed_password = bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Check if user 'root' exists
cursor.execute("SELECT * FROM secure_users WHERE username = 'root'")
user = cursor.fetchone()

if user:
    # Update password and salt
    cursor.execute("UPDATE secure_users SET password_hash = ?, salt = ? WHERE username = 'root'", (hashed_password, salt.decode('utf-8')))
    print('Password for root updated successfully with bcrypt.')
else:
    # Create user 'root' if not exists
    cursor.execute("INSERT INTO secure_users (username, password_hash, salt, role, is_active) VALUES (?, ?, ?, ?, ?)", ('root', hashed_password, salt.decode('utf-8'), 'root', True))
    print('User root created with password rootpass (bcrypt). ')

conn.commit()
conn.close()
