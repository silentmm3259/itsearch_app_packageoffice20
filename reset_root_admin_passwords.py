import sqlite3
import hashlib
import secrets

DB_PATH = 'db/encrypted_data_center.db'
USERS = [
    ('ROOT', 'ROOT'),
    ('admin', 'ADMIN')
]

conn = sqlite3.connect(DB_PATH)
c = conn.cursor()
for username, new_password in USERS:
    salt = secrets.token_hex(32)
    hash_obj = hashlib.pbkdf2_hmac('sha256', new_password.encode('utf-8'), salt.encode('utf-8'), 100000)
    password_hash = hash_obj.hex()
    c.execute("""
        UPDATE secure_users SET password_hash=?, salt=?, password_changed=0 WHERE username=?
    """, (password_hash, salt, username))
conn.commit()
conn.close()
print('ROOT and ADMIN passwords have been reset. Users will be forced to change password on next login.') 