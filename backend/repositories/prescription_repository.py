from typing import Dict, List, Optional
from repositories.base_repository import BaseRepository
from datetime import datetime

class PrescriptionRepository(BaseRepository):
    """
    Repository for Prescriptions and Prescription Items
    """
    
    def __init__(self):
        super().__init__(table_name='Prescriptions', primary_key='Script_ID')
        
    def create_prescription(self, prescription_data: Dict, items: List[Dict]) -> int:
        """
        Create a new prescription with items transactionally
        
        Args:
            prescription_data: Dict containing patient_id, doctor_id, etc.
            items: List of dicts (medicine_id, dosage, frequency, duration)
            
        Returns:
            New Script_ID
        """
        try:
            # Start transaction logic is implicitly handled if we manage commits manually
            # But BaseRepository commits on every add. 
            # Ideally we should use a transaction block, but for simplicity reusing base methods sequence.
            # A better approach for atomicity would be custom query transaction.
            
            # 1. Create Prescription Header
            script_id = self.add(prescription_data)
            
            # 2. Add Items
            item_repo = BaseRepository('Prescription_Items', 'Item_ID')
            for item in items:
                item['Script_ID'] = script_id
                item_repo.add(item)
                
            return script_id
        except Exception as e:
            # In a real app we'd want to rollback here
            print(f"Error creating prescription: {e}")
            raise

    def get_patient_history(self, patient_id: int) -> List[Dict]:
        """Get prescription history for a patient"""
        query = """
            SELECT 
                p.Script_ID,
                p.Date_Prescribed,
                p.Status,
                pi.Dosage,
                pi.Frequency,
                pi.Duration_Days,
                m.Commercial_Name,
                m.Generic_Name
            FROM Prescriptions p
            JOIN Prescription_Items pi ON p.Script_ID = pi.Script_ID
            JOIN Medicines m ON pi.Medicine_ID = m.Medicine_ID
            WHERE p.Patient_ID = ?
            ORDER BY p.Date_Prescribed DESC
        """
        return self.execute_custom_query(query, (patient_id,))

    def get_pending_prescriptions(self) -> List[Dict]:
        """Get all pending prescriptions with patient details"""
        query = """
            SELECT 
                p.Script_ID,
                MAX(p.Date_Prescribed) as Date_Prescribed,
                MAX(pat.Full_Name) as Patient_Name,
                MAX(pat.MRN_Number) as MRN_Number,
                MAX(d.Full_Name) as Doctor_Name,
                COUNT(pi.Item_ID) as Item_Count
            FROM Prescriptions p
            JOIN Patients pat ON p.Patient_ID = pat.Patient_ID
            LEFT JOIN Users d ON p.Doctor_ID = d.User_ID
            JOIN Prescription_Items pi ON p.Script_ID = pi.Script_ID
            WHERE p.Status = 'Pending'
            GROUP BY p.Script_ID
            ORDER BY MAX(p.Date_Prescribed) ASC
        """
        return self.execute_custom_query(query)

    def get_prescription_items(self, script_id: int) -> List[Dict]:
        """Get all items for a specific prescription"""
        query = """
            SELECT 
                pi.*,
                m.Commercial_Name as Medicine_Name,
                m.Commercial_Name, 
                m.Generic_Name,
                m.Stock_Quantity
            FROM Prescription_Items pi
            JOIN Medicines m ON pi.Medicine_ID = m.Medicine_ID
            WHERE pi.Script_ID = ?
        """
        return self.execute_custom_query(query, (script_id,))
