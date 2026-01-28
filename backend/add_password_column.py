import pyodbc
from database.db_connection import get_db_connection

def add_password_column():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Check if column exists
        check_query = """
            SELECT COL_LENGTH('Users', 'Password_Hash')
        """
        cursor.execute(check_query)
        if cursor.fetchone()[0] is not None:
            print("pPassword_Hash column already exists.")
        else:
            print("Adding Password_Hash column...")
            alter_query = "ALTER TABLE Users ADD Password_Hash NVARCHAR(255)"
            cursor.execute(alter_query)
            conn.commit()
            print("✅ Password_Hash column added successfully!")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        conn.rollback()
    finally:
        conn.close()

if __name__ == '__main__':
    add_password_column()
