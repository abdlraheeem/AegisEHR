from repositories.base_repository import BaseRepository
from datetime import datetime

# Prototype users
users_to_add = [
    {'username': 'admin', 'full_name': 'System Administrator', 'pass': 'admin123', 'role': 'admin'},
    {'username': 'doctor', 'full_name': 'Dr. Sarah Khan', 'pass': 'doc123', 'role': 'doctor'},
    {'username': 'nurse', 'full_name': 'Nurse Fatima', 'pass': 'nurse123', 'role': 'nurse'},
    {'username': 'receptionist', 'full_name': 'Receptionist Ali', 'pass': 'rec123', 'role': 'receptionist'},
    {'username': 'pharmacist', 'full_name': 'Mr. Bilal', 'pass': 'pharma123', 'role': 'pharmacist'}
]

def populate_users():
    repo = BaseRepository('Users', 'User_ID')
    
    print("Populating users...")
    
    for u in users_to_add:
        # Check if user exists
        check = repo.execute_custom_query("SELECT * FROM Users WHERE Username = ?", (u['username'],))
        
        if check:
            print(f"Update: {u['username']}")
            # Update password if already exists
            user_id = check[0]['User_ID']
            repo.update(user_id, {'Password_Hash': u['pass']})
        else:
            print(f"Create: {u['username']}")
            repo.add({
                'Username': u['username'],
                'Full_Name': u['full_name'],
                'Role': u['role'],
                'Password_Hash': u['pass'], # In production, hash this!
                'Is_Active': 1,
                'Created_At': datetime.now()
            })
            
    print("✅ Users populated successfully!")

if __name__ == '__main__':
    populate_users()
