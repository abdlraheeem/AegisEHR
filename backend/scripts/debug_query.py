
import pyodbc
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database.db_connection import get_db_connection

def debug_queries():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        print("1. All Pending Prescriptions:")
        cursor.execute("SELECT Script_ID, Status, Patient_ID FROM Prescriptions WHERE Status = 'Pending'")
        rows = cursor.fetchall()
        print(f"Rows found: {len(rows)}")
        for r in rows: print(r)

        if not rows:
            return

        sid = rows[0][0]
        
        print(f"\n2. Items for Script {sid}:")
        cursor.execute("SELECT * FROM Prescription_Items WHERE Script_ID = ?", (sid,))
        items = cursor.fetchall()
        print(f"Items found: {len(items)}")
        for i in items: print(i)
        
        print("\n3. Full Joined Query Test:")
        query = """
            SELECT p.Script_ID 
            FROM Prescriptions p
            JOIN Patients pat ON p.Patient_ID = pat.Patient_ID
            JOIN Prescription_Items pi ON p.Script_ID = pi.Script_ID
            WHERE p.Status = 'Pending'
        """
        cursor.execute(query)
        print(f"Joined rows: {len(cursor.fetchall())}")
        
        print("\n4. Group By Query Test:")
        query = """
            SELECT p.Script_ID, COUNT(pi.Item_ID)
            FROM Prescriptions p
            JOIN Patients pat ON p.Patient_ID = pat.Patient_ID
            JOIN Prescription_Items pi ON p.Script_ID = pi.Script_ID
            WHERE p.Status = 'Pending'
            GROUP BY p.Script_ID
        """
        cursor.execute(query)
        print(f"Grouped rows: {len(cursor.fetchall())}")

    except Exception as e:
        print(f"Error: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    debug_queries()
