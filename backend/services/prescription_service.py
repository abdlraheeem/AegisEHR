from datetime import datetime
from typing import Dict, List, Tuple
from repositories.prescription_repository import PrescriptionRepository
from repositories.medicine_repository import MedicineRepository

class PrescriptionService:
    """
    Service for handling prescription business logic
    """

    def __init__(self, prescription_repo: PrescriptionRepository, medicine_repo: MedicineRepository):
        self.prescription_repo = prescription_repo
        self.medicine_repo = medicine_repo

    def get_pending_prescriptions_detailed(self) -> List[Dict]:
        """
        Get all pending prescriptions with full item details
        """
        prescriptions = self.prescription_repo.get_pending_prescriptions()
        
        for script in prescriptions:
            script['items'] = self.prescription_repo.get_prescription_items(script['Script_ID'])
            
        return prescriptions

    def dispense_prescription(self, script_id: int, pharmacist_id: int) -> Tuple[bool, str]:
        """
        Dispense a prescription
        1. Check stock availability
        2. Deduct stock
        3. Update prescription status
        """
        try:
            # Get items
            items = self.prescription_repo.get_prescription_items(script_id)
            if not items:
                return False, "Prescription has no items"

            # Check stock
            for item in items:
                if item['Stock_Quantity'] < item['Duration_Days']: # Assuming 1 unit per day for simplicity or logic needed
                     # Just checking based on what's available vs generic 'quantity' logic
                     # In real app, dosage parsing would be needed. 
                     # For now, let's assume we just deduct a fixed amount or parse if possible.
                     # The simple logic: We don't have a 'Quantity' field in Items, just Dosage/Duration.
                     # Let's assume for this MVP that checking stock > 0 is enough, 
                     # AND we will deduct 'Duration_Days' * 1 as a rough estimate or 10 units?
                     # Let's deduct 10 units per item for now as a placeholder unless we parse "1-0-1" strings.
                     if item['Stock_Quantity'] <= 0:
                         return False, f"Medicine {item['Commercial_Name']} is out of stock"

            # Deduct stock (simplified: deducting 10 units per item)
            for item in items:
                # Real logic: parse dosage (1-0-1 = 3) * duration (5) = 15
                deduct_amount = -10 
                self.medicine_repo.update_stock(item['Medicine_ID'], deduct_amount)

            # Update status
            self.prescription_repo.update(script_id, {
                'Status': 'Dispensed', 
                'Dispensed_By': pharmacist_id,
                'Dispensed_Date': datetime.now()
            })

            return True, "Prescription dispensed successfully"

        except Exception as e:
            return False, f"Dispensing failed: {str(e)}"
