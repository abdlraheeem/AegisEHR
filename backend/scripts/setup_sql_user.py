import pyodbc
import secrets
import string
import sys

def generate_password(length=20):
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
    return ''.join(secrets.choice(alphabet) for i in range(length))

def setup_sql_user():
    print("Starting SQL Server User Setup...")
    
    # Connection string for Local Windows Authentication (Host machine)
    # Using 'master' database to create logins
    conn_str = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=lap2p;"
        "DATABASE=master;"
        "Trusted_Connection=yes;"
    )

    try:
        conn = pyodbc.connect(conn_str, autocommit=True)
        cursor = conn.cursor()
        print("Connected to SQL Server (Master DB)")
        
        # 1. Check SQL Authentication Mode (Mixed Mode)
        print("Checking Authentication Mode...")
        cursor.execute("SELECT CAST(SERVERPROPERTY('IsIntegratedSecurityOnly') AS INT)")
        is_windows_only = cursor.fetchone()[0]
        
        if is_windows_only == 1:
            print("WARNING: SQL Server is in 'Windows Authentication mode' only.")
            print("   Enabling 'SQL Server and Windows Authentication mode' (Mixed Mode)...")
            
            # Enable Mixed Mode
            try:
                cursor.execute("EXEC xp_instance_regwrite N'HKEY_LOCAL_MACHINE', N'Software\\Microsoft\\MSSQLServer\\MSSQLServer', N'LoginMode', REG_DWORD, 2")
                print("   Mixed Mode enabled via Registry.")
                print("   IMPORTANT: You MUST restart the 'SQL Server (MSSQLSERVER)' service for this change to take effect!")
            except Exception as e:
                print(f"   Could not enable Mixed Mode automatically: {e}")
                print("   Please enable 'SQL Server and Windows Authentication mode' manually in SSMS > Server Properties > Security.")

        # 2. Create Login
        username = "AegisDockerUser"
        password = generate_password()
        
        print(f"Creating Login: {username}")
        
        # Check if login exists
        cursor.execute("SELECT name FROM sys.sql_logins WHERE name = ?", username)
        if cursor.fetchone():
            print("   Login already exists. Resetting password...")
            cursor.execute(f"ALTER LOGIN [{username}] WITH PASSWORD = '{password}'")
        else:
            cursor.execute(f"CREATE LOGIN [{username}] WITH PASSWORD = '{password}', CHECK_POLICY = OFF")
            print("   Login created.")

        # 3. Create User in AegisDB
        print("Switching to AegisDB...")
        cursor.execute("USE AegisDB")
        
        # Check if user exists in DB
        cursor.execute("SELECT name FROM sys.database_principals WHERE name = ?", username)
        if not cursor.fetchone():
            cursor.execute(f"CREATE USER [{username}] FOR LOGIN [{username}]")
            print("   User created in AegisDB.")
        else:
            print("   User already exists in AegisDB.")

        # 4. Grant Permissions
        print("Granting permissions...")
        cursor.execute(f"ALTER ROLE db_datareader ADD MEMBER [{username}]")
        cursor.execute(f"ALTER ROLE db_datawriter ADD MEMBER [{username}]")
        print("   Read/Write permissions granted.")
        
        print("\n" + "="*50)
        print("SETUP COMPLETE!")
        print("="*50)
        print(f"DB_SERVER=host.docker.internal")
        print(f"DB_USER={username}")
        print(f"DB_PASSWORD={password}")
        print("="*50)
        print("\nCOPY the lines above and paste them into your backend/.env file.")
        
        if is_windows_only == 1:
             print("\nREMINDER: Restart SQL Server Service if you haven't already!")

    except Exception as e:
        print(f"\nERROR: {e}")
        print("Make sure you are running this script on your Windows Host machine where SQL Server is installed.")

if __name__ == "__main__":
    setup_sql_user()
