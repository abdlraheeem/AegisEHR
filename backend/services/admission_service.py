#Admission Service
#Business logic for patient admissions and discharges

# SOLID Principles:
# Single Responsibility: Only handles admission business logic
# Dependency Inversion: Depends on repository abstractions
# Open/Closed: Can be extended without modification

from datetime import datetime
from typing import Optional, Dict, List
from repositories.base_repository import BaseRepository


class AdmissionService:
    """
    Service class for managing patient admissions
    Encapsulates business rules and workflows
    """
    
    def __init__(self, admission_repo: BaseRepository, bed_repo: BaseRepository):
        """
        Initialize with repository dependencies
        
        Args:
            admission_repo: Repository for Admissions table
            bed_repo: Repository for Beds table
        """
        self.admission_repo = admission_repo
        self.bed_repo = bed_repo
    
    def admit_patient(
        self, 
        patient_id: int, 
        bed_id: int, 
        diagnosis: Optional[str] = None
    ) -> tuple[bool, str, Optional[int]]:
        """
        Admit a patient to a bed
        
        Business Rules:
        - Bed must be available (not occupied)
        - Patient cannot have active admission
        - Bed is marked as occupied after admission
        
        Args:
            patient_id: Patient ID to admit
            bed_id: Bed ID to assign
            diagnosis: Initial diagnosis (optional)
            
        Returns:
            Tuple of (success, message, admission_id)
        """
        try:
            # Check if patient already has active admission
            active_admission = self._get_active_admission(patient_id)
            if active_admission:
                return (False, "Patient already has an active admission", None)
            
            # Check if bed is available
            bed = self.bed_repo.get_by_id(bed_id)
            if not bed:
                return (False, "Bed not found", None)
            
            if bed.get('Is_Occupied'):
                return (False, "Bed is already occupied", None)
            
            # Create admission record
            admission_data = {
                'Patient_ID': patient_id,
                'Bed_ID': bed_id,
                'Admission_Date': datetime.now(),
                'Diagnosis': diagnosis,
                'Status': 'Active'
            }
            
            admission_id = self.admission_repo.add(admission_data)
            
            # Mark bed as occupied
            self.bed_repo.update(bed_id, {'Is_Occupied': 1})
            
            return (True, "Patient admitted successfully", admission_id)
            
        except Exception as e:
            return (False, f"Admission failed: {str(e)}", None)
    
    def discharge_patient(
        self, 
        admission_id: int,
        discharge_notes: Optional[str] = None
    ) -> tuple[bool, str]:
        """
        Discharge a patient
        
        Business Rules:
        - Admission must exist and be active
        - Bed is marked as available after discharge
        - Discharge date is recorded
        
        Args:
            admission_id: Admission ID to discharge
            discharge_notes: Optional discharge notes
            
        Returns:
            Tuple of (success, message)
        """
        try:
            # Get admission details
            admission = self.admission_repo.get_by_id(admission_id)
            if not admission:
                return (False, "Admission not found")
            
            if admission.get('Discharge_Date'):
                return (False, "Patient already discharged")
            
            # Update admission record
            discharge_data = {
                'Discharge_Date': datetime.now(),
                'Status': 'Discharged'
            }
            
            self.admission_repo.update(admission_id, discharge_data)
            
            # Free up the bed
            bed_id = admission.get('Bed_ID')
            if bed_id:
                self.bed_repo.update(bed_id, {'Is_Occupied': 0})
            
            return (True, "Patient discharged successfully")
            
        except Exception as e:
            return (False, f"Discharge failed: {str(e)}")
    
    def transfer_patient(
        self, 
        admission_id: int, 
        new_bed_id: int
    ) -> tuple[bool, str]:
        """
        Transfer patient to different bed
        
        Business Rules:
        - New bed must be available
        - Old bed is freed, new bed is occupied
        
        Args:
            admission_id: Current admission ID
            new_bed_id: Target bed ID
            
        Returns:
            Tuple of (success, message)
        """
        try:
            # Get current admission
            admission = self.admission_repo.get_by_id(admission_id)
            if not admission or admission.get('Discharge_Date'):
                return (False, "Invalid or inactive admission")
            
            old_bed_id = admission.get('Bed_ID')
            
            # Check new bed availability
            new_bed = self.bed_repo.get_by_id(new_bed_id)
            if not new_bed or new_bed.get('Is_Occupied'):
                return (False, "New bed is not available")
            
            # Update admission with new bed
            self.admission_repo.update(admission_id, {'Bed_ID': new_bed_id})
            
            # Update bed statuses
            self.bed_repo.update(old_bed_id, {'Is_Occupied': 0})
            self.bed_repo.update(new_bed_id, {'Is_Occupied': 1})
            
            return (True, "Patient transferred successfully")
            
        except Exception as e:
            return (False, f"Transfer failed: {str(e)}")
    
    def get_admission_history(self, patient_id: int) -> List[Dict]:
        """
        Get complete admission history for a patient
        
        Args:
            patient_id: Patient ID
            
        Returns:
            List of admission records with bed and ward details
        """
        query = """
            SELECT 
                a.*,
                b.Bed_Number,
                w.Ward_Name,
                w.Risk_Level
            FROM Admissions a
            LEFT JOIN Beds b ON a.Bed_ID = b.Bed_ID
            LEFT JOIN Wards w ON b.Ward_ID = w.Ward_ID
            WHERE a.Patient_ID = ?
            ORDER BY a.Admission_Date DESC
        """
        return self.admission_repo.execute_custom_query(query, (patient_id,))
    
    def get_active_admissions_by_ward(self, ward_id: int) -> List[Dict]:
        """
        Get all active admissions in a specific ward
        
        Args:
            ward_id: Ward ID
            
        Returns:
            List of active admissions with patient details
        """
        query = """
            SELECT 
                a.*,
                p.Full_Name,
                p.MRN_Number,
                p.Infection_Status,
                b.Bed_Number
            FROM Admissions a
            INNER JOIN Patients p ON a.Patient_ID = p.Patient_ID
            INNER JOIN Beds b ON a.Bed_ID = b.Bed_ID
            WHERE b.Ward_ID = ? AND a.Discharge_Date IS NULL
            ORDER BY b.Bed_Number
        """
        return self.admission_repo.execute_custom_query(query, (ward_id,))
    
    def _get_active_admission(self, patient_id: int) -> Optional[Dict]:
        """
        Check if patient has active admission
        
        Args:
            patient_id: Patient ID
            
        Returns:
            Active admission record or None
        """
        query = """
            SELECT * FROM Admissions 
            WHERE Patient_ID = ? AND Discharge_Date IS NULL
        """
        results = self.admission_repo.execute_custom_query(query, (patient_id,))
        return results[0] if results else None
    
    def get_admission_statistics(self) -> Dict:
        """
        Get admission statistics for dashboard
        
        Returns:
            Dictionary with admission metrics
        """
        stats = {}
        
        # Total active admissions
        active_query = "SELECT COUNT(*) as Active FROM Admissions WHERE Discharge_Date IS NULL"
        stats['active_admissions'] = self.admission_repo.execute_custom_query(active_query)[0]['Active']
        
        # Total discharges today
        today_query = """
            SELECT COUNT(*) as Today 
            FROM Admissions 
            WHERE CAST(Discharge_Date AS DATE) = CAST(GETDATE() AS DATE)
        """
        stats['discharges_today'] = self.admission_repo.execute_custom_query(today_query)[0]['Today']
        
        # Average length of stay
        los_query = """
            SELECT AVG(DATEDIFF(day, Admission_Date, ISNULL(Discharge_Date, GETDATE()))) as AvgLOS
            FROM Admissions
        """
        stats['avg_length_of_stay'] = self.admission_repo.execute_custom_query(los_query)[0]['AvgLOS']
        
        return stats