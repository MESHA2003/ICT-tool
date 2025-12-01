import os
import sqlite3

# ✅ Define database location in AppData (user-writable)
APP_FOLDER = os.path.join(os.getenv("APPDATA"), "BumbuliICTTools")
os.makedirs(APP_FOLDER, exist_ok=True)

DB_NAME = os.path.join(APP_FOLDER, "bumbuli_tools.db")

def connect_db():
    return sqlite3.connect(DB_NAME)

def init_db():
    conn = connect_db()
    cursor = conn.cursor()

    # Create tools table with condition column
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tools (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            model TEXT,
            type TEXT,
            serial_number TEXT,
            assigned_to TEXT,
            department TEXT,
            assigned_date TEXT,
            status TEXT,
            has_virus TEXT,
            condition TEXT DEFAULT 'good'
        )
    ''')

    # Create admins table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    ''')

    conn.commit()
    conn.close()

def add_condition_column():
    """Add 'condition' column if it does not exist (for existing DBs)"""
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("PRAGMA table_info(tools)")
    columns = [info[1] for info in cursor.fetchall()]
    if "condition" not in columns:
        cursor.execute("ALTER TABLE tools ADD COLUMN condition TEXT DEFAULT 'good'")
        conn.commit()
    conn.close()

def get_all_tools():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM tools")
    rows = cursor.fetchall()
    conn.close()
    return rows

def add_tool(data):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO tools (name, model, type, serial_number, assigned_to, department, assigned_date, status, has_virus, condition)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', data)
    conn.commit()
    conn.close()

def delete_tool(tool_id):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM tools WHERE id = ?", (tool_id,))
    conn.commit()
    conn.close()

def get_tools_by_search(query):
    conn = connect_db()
    cursor = conn.cursor()
    like_query = f"%{query}%"
    cursor.execute('''
        SELECT * FROM tools
        WHERE name LIKE ? OR serial_number LIKE ?
    ''', (like_query, like_query))
    rows = cursor.fetchall()
    conn.close()
    return rows

def update_tool(tool_id, data):
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute('''
        UPDATE tools SET
            name = ?,
            model = ?,
            type = ?,
            serial_number = ?,
            assigned_to = ?,
            department = ?,
            assigned_date = ?,
            status = ?,
            has_virus = ?,
            condition = ?
        WHERE id = ?
    ''', (*data, tool_id))
    conn.commit()
    conn.close()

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
