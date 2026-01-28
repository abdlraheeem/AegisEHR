#Patient Model
#Represents a patient entity in the system

#SOLID Principles:
# Single Responsibility: Only represents patient data
# Open/Closed: Can be extended with additional properties


from datetime import date, datetime
from typing import Optional


class Patient:
    """
    Patient domain model
    Encapsulates patient information and business rules
    """
    
    def __init__(
        self,
        patient_id: Optional[int] = None,
        mrn_number: Optional[str] = None,
        full_name: str = "",
        dob: Optional[date] = None,
        gender: Optional[str] = None,
        contact_number: Optional[str] = None,
        emergency_contact: Optional[str] = None,
        infection_status: str = "Unknown",
        bill_status: str = "Pending",
        created_at: Optional[datetime] = None
    ):
        """Initialize Patient object"""
        self.patient_id = patient_id
        self.mrn_number = mrn_number
        self.full_name = full_name
        self.dob = dob
        self.gender = gender
        self.contact_number = contact_number
        self.emergency_contact = emergency_contact
        self.infection_status = infection_status
        self.bill_status = bill_status
        self.created_at = created_at
    
    @property
    def age(self) -> Optional[int]:
        """Calculate patient age from date of birth"""
        if self.dob:
            today = date.today()
            return today.year - self.dob.year - (
                (today.month, today.day) < (self.dob.month, self.dob.day)
            )
        return None
    
    def is_isolated(self) -> bool:
        """Check if patient requires isolation"""
        high_risk_conditions = [
            'COVID-19 Positive', 'TB Suspected', 'MRSA Positive',
            'MDR Infection', 'Highly Contagious'
        ]
        return self.infection_status in high_risk_conditions
    
    def to_dict(self) -> dict:
        """Convert patient object to dictionary"""
        return {
            'patient_id': self.patient_id,
            'mrn_number': self.mrn_number,
            'full_name': self.full_name,
            'dob': self.dob.isoformat() if self.dob else None,
            'gender': self.gender,
            'age': self.age,
            'contact_number': self.contact_number,
            'emergency_contact': self.emergency_contact,
            'infection_status': self.infection_status,
            'bill_status': self.bill_status,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    @staticmethod
    def from_dict(data: dict) -> 'Patient':
        """Create Patient object from dictionary"""
        return Patient(
            patient_id=data.get('Patient_ID'),
            mrn_number=data.get('MRN_Number'),
            full_name=data.get('Full_Name', ''),
            dob=data.get('DOB'),
            gender=data.get('Gender'),
            contact_number=data.get('Contact_Number'),
            emergency_contact=data.get('Emergency_Contact'),
            infection_status=data.get('Infection_Status', 'Unknown'),
            bill_status=data.get('Bill_Status', 'Pending'),
            created_at=data.get('Created_At')
        )
    
    def __repr__(self) -> str:
        """String representation of Patient"""
        return f"<Patient(id={self.patient_id}, name='{self.full_name}', mrn='{self.mrn_number}')>"
    
    def validate(self) -> tuple[bool, list[str]]:
        """
        Validate patient data
        
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        if not self.full_name or len(self.full_name.strip()) < 3:
            errors.append("Full name must be at least 3 characters")
        
        if not self.dob:
            errors.append("Date of birth is required")
        elif self.dob > date.today():
            errors.append("Date of birth cannot be in the future")
        
        if self.gender and self.gender not in ['M', 'F', 'O']:
            errors.append("Gender must be M, F, or O")
        
        if self.contact_number and not self.contact_number.replace('-', '').replace('+', '').isdigit():
            errors.append("Contact number must contain only digits and hyphens")
        
        return (len(errors) == 0, errors)