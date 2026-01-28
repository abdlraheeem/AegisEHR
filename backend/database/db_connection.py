import pyodbc
import os

def get_db_connection() -> pyodbc.Connection:
    """
    Create and return a NEW database connection.
    Safe for Flask apps.
    """
    try:
        # Check for environment variables (Cloud/Docker Mode)
        server = os.environ.get('DB_SERVER')
        database = os.environ.get('DB_NAME', 'AegisDB')
        user = os.environ.get('DB_USER')
        password = os.environ.get('DB_PASSWORD')

        if server and user and password:
            # SQL Authentication (Cloud/Docker)
            conn_str = (
                f"DRIVER={{ODBC Driver 17 for SQL Server}};"
                f"SERVER={server};"
                f"DATABASE={database};"
                f"UID={user};"
                f"PWD={password};"
            )
        else:
            # Windows Authentication (Local Dev)
            conn_str = (
                "DRIVER={ODBC Driver 17 for SQL Server};"
                "SERVER=lap2p;"
                "DATABASE=AegisDB;"
                "Trusted_Connection=yes;"
            )

        conn = pyodbc.connect(conn_str)
        return conn
    except pyodbc.Error as e:
        print(f"❌ Database connection failed: {e}")
        raise
