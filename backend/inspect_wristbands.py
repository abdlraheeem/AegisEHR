from repositories.base_repository import BaseRepository
from flask import Flask

app = Flask(__name__)

def inspect_wristbands():
    try:
        repo = BaseRepository('Wristbands', 'Wristband_ID')
        # Try to select one row to see keys/columns, or empty result with keys
        query = "SELECT TOP 1 * FROM Wristbands"
        result = repo.execute_custom_query(query)
        
        if result:
            print("Columns found:", list(result[0].keys()))
        else:
            # If empty, we can't easily get columns via this method unless we query schema
            # But let's try querying schema information_schema
            query = "SELECT COLUMN_NAME FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME = 'Wristbands'"
            cols = repo.execute_custom_query(query)
            print("Columns from Schema:", [c['COLUMN_NAME'] for c in cols])
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    inspect_wristbands()
