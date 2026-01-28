from repositories.base_repository import BaseRepository
from datetime import datetime

# Initialize repositories
wristband_repo = BaseRepository('Wristbands', 'Wristband_ID')
patient_repo = BaseRepository('Patients', 'Patient_ID')

print("--- LAST 5 PATIENTS ---")
patients = patient_repo.execute_custom_query("SELECT TOP 5 * FROM Patients ORDER BY Patient_ID DESC")
for p in patients:
    print(f"ID: {p['Patient_ID']}, Name: {p['Full_Name']}, MRN: {p['MRN_Number']}")

print("\n--- LAST 5 WRISTBANDS ---")
wristbands = wristband_repo.execute_custom_query("SELECT TOP 5 * FROM Wristbands ORDER BY Wristband_ID DESC")
for w in wristbands:
    print(f"ID: {w['Wristband_ID']}, Patient_ID: {w['Patient_ID']}, Hash: '{w['QR_Hash']}', Active: {w['Is_Active']}")

print("\n--- VERIFICATION TEST ---")
if wristbands:
    last_hash = wristbands[0]['QR_Hash']
    print(f"Testing hash: '{last_hash}'")
    
    # Simulate the query from PatientRepository.get_by_wristband
    query = """
        SELECT p.*, w.QR_Hash, w.Is_Active as Wristband_Active
        FROM Patients p
        INNER JOIN Wristbands w ON p.Patient_ID = w.Patient_ID
        WHERE w.QR_Hash = ? AND w.Is_Active = 1
    """
    result = patient_repo.execute_custom_query(query, (last_hash,))
    if result:
        print("✅ SUCCESS: Verification query returned patient:", result[0]['Full_Name'])
    else:
        print("❌ FAILURE: Verification query returned nothing!")
else:
    print("No wristbands found to test.")
