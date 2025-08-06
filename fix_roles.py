import sqlite3

DB_PATH = 'db/encrypted_data_center.db'

conn = sqlite3.connect(DB_PATH)
c = conn.cursor()
c.execute("UPDATE secure_users SET role='ROOT' WHERE username='ROOT'")
c.execute("UPDATE secure_users SET role='admin' WHERE username='admin'")
c.execute("UPDATE secure_users SET role='guest' WHERE username!='ROOT' AND username!='admin'")
conn.commit()
conn.close()
print('Roles updated successfully.') 