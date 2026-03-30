import pyodbc
import os

def get_db_connection() -> pyodbc.Connection:
    """
    Create and return a NEW database connection.
    Safe for Flask apps.
    """
    try:
        installed_drivers = [d for d in pyodbc.drivers()]
        # Prefer newer driver if available, but fall back to what exists on this machine.
        preferred_drivers = [
            'ODBC Driver 18 for SQL Server',
            'ODBC Driver 17 for SQL Server',
        ]
        selected_driver = None
        for d in preferred_drivers:
            if d in installed_drivers:
                selected_driver = d
                break

        if not selected_driver:
            raise RuntimeError(
                'No supported SQL Server ODBC driver found. '
                f'Installed drivers: {installed_drivers}'
            )

        # Check for environment variables (Cloud/Docker Mode)
        server = os.environ.get('DB_SERVER')
        database = os.environ.get('DB_NAME', 'AegisDB')
        user = os.environ.get('DB_USER')
        password = os.environ.get('DB_PASSWORD')

        if server and user and password:
            # SQL Authentication (Cloud/Docker)
            conn_str = (
                f"DRIVER={{{selected_driver}}};"
                f"SERVER={server};"
                f"DATABASE={database};"
                f"UID={user};"
                f"PWD={password};"
                f"TrustServerCertificate=yes;"
                "Connection Timeout=5;"
            )
        else:
            # Windows Authentication (Local Dev)
            # Try getting server from env or default to 'lap2p'
            local_server = os.environ.get('DB_SERVER', 'lap2p')
            conn_str = (
                f"DRIVER={{{selected_driver}}};"
                f"SERVER={local_server};"
                "DATABASE=AegisDB;"
                "Trusted_Connection=yes;"
                "Connection Timeout=5;"
            )

        conn = pyodbc.connect(conn_str)
        return conn
    except pyodbc.Error as e:
        print(f"ERROR: Database connection failed: {e}")
        raise
