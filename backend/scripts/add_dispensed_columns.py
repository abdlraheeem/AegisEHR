
import pyodbc
import sys
import os

# Add parent directory to path to import db connection
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_connection import get_db_connection

def add_columns():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        print("Checking for missing columns...")
        
        # Check if columns exist
        cursor.execute("SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = 'Prescriptions'")
        columns = [row[0] for row in cursor.fetchall()]
        
        if 'Dispensed_By' not in columns:
            print("Adding Dispensed_By column...")
            cursor.execute("ALTER TABLE Prescriptions ADD Dispensed_By INT NULL")
        else:
            print("Dispensed_By column already exists.")
            
        if 'Dispensed_Date' not in columns:
            print("Adding Dispensed_Date column...")
            cursor.execute("ALTER TABLE Prescriptions ADD Dispensed_Date DATETIME NULL")
        else:
            print("Dispensed_Date column already exists.")
            
        conn.commit()
        print("✅ Database schema updated successfully.")
        
    except Exception as e:
        print(f"❌ Error updating schema: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == "__main__":
    add_columns()
