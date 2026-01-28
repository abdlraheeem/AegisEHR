from repositories.base_repository import BaseRepository
from flask import Flask

app = Flask(__name__)

def inspect_users():
    try:
        repo = BaseRepository('Users', 'User_ID')
        # Try to select one row to see keys/columns
        query = "SELECT TOP 1 * FROM Users"
        result = repo.execute_custom_query(query)
        
        if result:
            print("--- COLUMNS ---")
            for key in result[0].keys():
                print(key)
        else:
            print("Users table exists but is empty.")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    inspect_users()
