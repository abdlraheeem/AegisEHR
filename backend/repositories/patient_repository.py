#Patient Repository
# Handles all database operations for Patient entity

# SOLID Principles:
# Single Responsibility: Only handles patient data persistence
# Dependency Inversion: Depends on abstract base repository
# Liskov Substitution: Can replace BaseRepository

from typing import List, Optional, Dict
from repositories.base_repository import BaseRepository
from models.patient import Patient


class PatientRepository(BaseRepository):
    """
    Repository for Patient entity
    Extends BaseRepository with patient-specific queries
    """
    
    def __init__(self):
        """Initialize with Patients table"""
        super().__init__(table_name='Patients', primary_key='Patient_ID')
    
    def get_by_mrn(self, mrn_number: str) -> Optional[Dict]:
        """
        Find patient by MRN number
        
        Args:
            mrn_number: Medical Record Number
            
        Returns:
            Patient data dictionary or None
        """
        query = "SELECT * FROM Patients WHERE MRN_Number = ?"
        results = self.execute_custom_query(query, (mrn_number,))
        return results[0] if results else None
    
    def get_by_wristband(self, qr_hash: str) -> Optional[Dict]:
        """
        Find patient by wristband QR code
        
        Args:
            qr_hash: QR code from wristband
            
        Returns:
            Patient data with wristband info or None
        """
        query = """
            SELECT p.*, w.QR_Hash, w.Is_Active as Wristband_Active
            FROM Patients p
            INNER JOIN Wristbands w ON p.Patient_ID = w.Patient_ID
            WHERE w.QR_Hash = ? AND w.Is_Active = 1
        """
        results = self.execute_custom_query(query, (qr_hash,))
        return results[0] if results else None
    
    def get_active_patients(self) -> List[Dict]:
        """
        Get all currently admitted patients
        
        Returns:
            List of active patient records
        """
        query = """
            SELECT DISTINCT p.*
            FROM Patients p
            INNER JOIN Admissions a ON p.Patient_ID = a.Patient_ID
            WHERE a.Discharge_Date IS NULL
            ORDER BY p.Full_Name
        """
        return self.execute_custom_query(query)
    
    def get_isolated_patients(self) -> List[Dict]:
        """
        Get all patients requiring isolation
        
        Returns:
            List of isolated patient records
        """
        query = """
            SELECT * FROM Patients 
            WHERE Infection_Status IN (
                'COVID-19 Positive', 'TB Suspected', 'MRSA Positive', 
                'MDR Infection', 'Highly Contagious'
            )
            ORDER BY Created_At DESC
        """
        return self.execute_custom_query(query)
    
    def get_patient_with_admission(self, patient_id: int) -> Optional[Dict]:
        """
        Get patient with current admission details
        
        Args:
            patient_id: Patient ID
            
        Returns:
            Patient data with admission info or None
        """
        query = """
            SELECT 
                p.*,
                a.Admission_ID,
                a.Admission_Date,
                a.Diagnosis,
                b.Bed_Number,
                w.Ward_Name
            FROM Patients p
            LEFT JOIN Admissions a ON p.Patient_ID = a.Patient_ID AND a.Discharge_Date IS NULL
            LEFT JOIN Beds b ON a.Bed_ID = b.Bed_ID
            LEFT JOIN Wards w ON b.Ward_ID = w.Ward_ID
            WHERE p.Patient_ID = ?
        """
        results = self.execute_custom_query(query, (patient_id,))
        return results[0] if results else None
    
    def search_patients(self, search_term: str) -> List[Dict]:
        """
        Search patients by name or MRN
        
        Args:
            search_term: Search keyword
            
        Returns:
            List of matching patient records
        """
        query = """
            SELECT * FROM Patients 
            WHERE Full_Name LIKE ? OR MRN_Number LIKE ?
            ORDER BY Full_Name
        """
        search_pattern = f"%{search_term}%"
        return self.execute_custom_query(query, (search_pattern, search_pattern))
    
    def get_pending_bills(self) -> List[Dict]:
        """
        Get all patients with pending bills
        
        Returns:
            List of patients with pending bills
        """
        query = """
            SELECT * FROM Patients 
            WHERE Bill_Status = 'Pending'
            ORDER BY Created_At
        """
        return self.execute_custom_query(query)
    
    def update_infection_status(self, patient_id: int, new_status: str) -> bool:
        """
        Update patient's infection status
        
        Args:
            patient_id: Patient ID
            new_status: New infection status
            
        Returns:
            True if updated successfully
        """
        return self.update(patient_id, {'Infection_Status': new_status})
    
    def update_bill_status(self, patient_id: int, new_status: str) -> bool:
        """
        Update patient's bill status
        
        Args:
            patient_id: Patient ID
            new_status: New bill status (Pending/Paid/Partial)
            
        Returns:
            True if updated successfully
        """
        return self.update(patient_id, {'Bill_Status': new_status})
    
    def get_patient_statistics(self) -> Dict:
        """
        Get patient statistics for dashboard
        
        Returns:
            Dictionary with various statistics
        """
        stats = {}
        
        # Total patients
        total_query = "SELECT COUNT(*) as Total FROM Patients"
        stats['total_patients'] = self.execute_custom_query(total_query)[0]['Total']
        
        # Active admissions
        active_query = """
            SELECT COUNT(*) as Active 
            FROM Admissions 
            WHERE Discharge_Date IS NULL
        """
        stats['active_admissions'] = self.execute_custom_query(active_query)[0]['Active']
        
        # Isolated patients
        isolated_query = """
            SELECT COUNT(*) as Isolated 
            FROM Patients 
            WHERE Infection_Status IN (
                'COVID-19 Positive', 'TB Suspected', 'MRSA Positive'
            )
        """
        stats['isolated_patients'] = self.execute_custom_query(isolated_query)[0]['Isolated']
        
        # Pending bills
        pending_query = """
            SELECT COUNT(*) as Pending 
            FROM Patients 
            WHERE Bill_Status = 'Pending'
        """
        stats['pending_bills'] = self.execute_custom_query(pending_query)[0]['Pending']
        
        return stats