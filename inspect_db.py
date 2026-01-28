import sqlite3
import os

db_path = os.path.join(os.getcwd(), 'backend', 'database', 'aegis.db')

if not os.path.exists(db_path):
    print(f"Database not found at {db_path}")
    exit(1)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

try:
    cursor.execute("PRAGMA table_info(Wristbands)")
    columns = cursor.fetchall()
    
    if not columns:
        print("Wristbands table not found")
        # List all tables
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = cursor.fetchall()
        print("Available tables:", tables)
    else:
        print("Wristbands Columns:")
        for col in columns:
            print(col)
            
except Exception as e:
    print(f"Error: {e}")
finally:
    conn.close()
