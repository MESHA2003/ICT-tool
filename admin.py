# admins.py

from db import connect_db

def get_all_admins():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM admins")
    rows = cursor.fetchall()
    conn.close()
    return rows

def add_admin(username, password):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO admins (username, password) VALUES (?, ?)", (username, password))
    conn.commit()
    conn.close()
