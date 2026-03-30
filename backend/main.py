#AegisEHR - Flask Backend API
#Main application entry point

#SOLID Principles:
# Single Responsibility: Each route handles one API endpoint
# Dependency Inversion: Uses repository and service abstractions

from flask import Flask, jsonify, request, session
from flask_cors import CORS
from datetime import datetime, date

from dotenv import load_dotenv
import os

load_dotenv()

# Import repositories
from repositories.base_repository import BaseRepository
from repositories.patient_repository import PatientRepository
from repositories.medicine_repository import MedicineRepository
from repositories.prescription_repository import PrescriptionRepository

from services.admission_service import AdmissionService
from services.prescription_service import PrescriptionService

# Import models
from models.patient import Patient
from models.medicine import Medicine


# ... (rest of imports)




# ============================================
# Flask App Configuration
# ============================================

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'default_insecure_secret_key') # Change in production
CORS(app, supports_credentials=True)  # Enable CORS with credentials

app.config['JSON_SORT_KEYS'] = False


# ============================================
# Helper Functions
# ============================================

def json_response(data, status=200):
    """Standard JSON response wrapper"""
    return jsonify(data), status


def error_response(message, status=400):
    """Standard error response"""
    return jsonify({'error': message}), status


# Custom JSON encoder for datetime objects
class DateTimeEncoder:
    @staticmethod
    def default(obj):
        if isinstance(obj, (datetime, date)):
            return obj.isoformat()
        return str(obj)


# ============================================
# QR Code Verification Routes
# ============================================

@app.route('/api/qr/verify', methods=['POST'])
def verify_qr_code():
    """
    Verify QR code from bed or wristband
    
    Request Body:
        {
            "qr_code": "BED-QR-A101-XY89Z" or "WRIST-QR-P001-ABC123XYZ"
        }
    """
    data = request.get_json()
    qr_code = data.get('qr_code', '').strip()
    print(f"DEBUG: Received QR code: '{qr_code}'") # Debug print
    
    if not qr_code:
        return error_response("QR code is required")
    
    try:
        if qr_code.startswith('BED-QR-'):
            # Bed QR code
            bed_repo = BaseRepository('Bed_Tags', 'Tag_ID')
            query = """
                SELECT 
                    bt.*, 
                    b.Bed_Number, 
                    b.Is_Occupied,
                    w.Ward_Name, 
                    w.Risk_Level,
                    p.Full_Name as Patient_Name,
                    p.MRN_Number,
                    p.Infection_Status
                FROM Bed_Tags bt
                INNER JOIN Beds b ON bt.Bed_ID = b.Bed_ID
                INNER JOIN Wards w ON b.Ward_ID = w.Ward_ID
                LEFT JOIN Admissions a ON b.Bed_ID = a.Bed_ID AND a.Discharge_Date IS NULL
                LEFT JOIN Patients p ON a.Patient_ID = p.Patient_ID
                WHERE bt.QR_String = ?
            """
            result = bed_repo.execute_custom_query(query, (qr_code,))
            
            if result:
                return json_response({
                    'type': 'bed',
                    'data': result[0]
                })
            else:
                return error_response("Invalid bed QR code", 404)
        
        elif qr_code.startswith('WRIST-QR-'):
            # Wristband QR code
            patient_repo = PatientRepository()
            patient = patient_repo.get_by_wristband(qr_code)
            
            if patient:
                # Get current admission
                admission_repo = BaseRepository('Admissions', 'Admission_ID')
                admission_query = """
                    SELECT a.*, b.Bed_Number, w.Ward_Name
                    FROM Admissions a
                    LEFT JOIN Beds b ON a.Bed_ID = b.Bed_ID
                    LEFT JOIN Wards w ON b.Ward_ID = w.Ward_ID
                    WHERE a.Patient_ID = ? AND a.Discharge_Date IS NULL
                """
                admission = admission_repo.execute_custom_query(admission_query, (patient['Patient_ID'],))
                
                return json_response({
                    'type': 'wristband',
                    'patient': patient,
                    'redirect_url': get_smart_redirect(patient['Patient_ID'])
                })
            else:
                return error_response(f"Invalid wristband or inactive: {qr_code}", 404)
        
        else:
            return error_response(f"Unknown QR code format: '{qr_code}'")
    
    except Exception as e:
        return error_response(f"Verification failed: {str(e)}", 500)


def get_smart_redirect(patient_id):
    """Determine redirect URL based on session"""
    if 'user_role' in session:
        # Clinical View
        return f"../doctor/patient-records.html?patient={patient_id}"
    else:
        # Public View (Sanitized)
        return f"../public/public_status.html?patient={patient_id}"

# ============================================
# Auth & Public Routes
# ============================================

@app.route('/api/login', methods=['POST'])
def login():
    """Handle staff login via Database"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        user_repo = BaseRepository('Users', 'User_ID')
        query = "SELECT * FROM Users WHERE Username = ?"
        user = user_repo.execute_custom_query(query, (username,))
        
        # In production, use password hashing (bcrypt/argon2)!
        if user and user[0]['Password_Hash'] == password:
            user_data = user[0]
            session.permanent = True
            session['user_id'] = user_data['User_ID']
            session['user_role'] = user_data['Role']
            
            # Return dashboard URL based on role
            dashboards = {
                'admin': 'admin/dashboard.html',
                'doctor': 'doctor/dashboard.html',
                'nurse': 'nurse/vitals.html',
                'receptionist': 'receptionist/dashboard.html',
                'pharmacist': 'pharmacist/dispense-meds.html'
            }
            
            return json_response({
                'message': 'Login successful',
                'redirect': dashboards.get(user_data['Role'], 'index.html')
            })
        
        return error_response("Invalid credentials", 401)
    except Exception as e:
        return error_response(f"Login error: {str(e)}", 500)


@app.route('/api/logout', methods=['POST'])
def logout():
    """Clear session"""
    session.clear()
    return json_response({'message': 'Logged out'})


@app.route('/api/public/patients/<int:patient_id>', methods=['GET'])
def get_public_patient_status(patient_id):
    """
    Get SANITIZED patient info for public view.
    Hides: Vitals, Meds, Infection Status
    """
    try:
        patient_repo = PatientRepository()
        patient = patient_repo.get_patient_with_admission(patient_id)
        
        if not patient:
            return error_response("Patient not found", 404)
            
        # SANITIZATION LOGIC
        # 1. Initials Only
        name_parts = patient['Full_Name'].split()
        initials = "".join([n[0].upper() for n in name_parts if n])
        
        # 2. Status
        status = "Admitted" if patient.get('Admission_ID') else "Discharged"
        
        sanitized_data = {
            'initials': initials,
            'ward': patient.get('Ward_Name', 'N/A'),
            'bed': patient.get('Bed_Number', 'N/A'),
            'status': status,
            'updated_at': datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        
        return json_response({'patient': sanitized_data})
        
    except Exception as e:
        return error_response(str(e), 500)


# ============================================
# User Routes
# ============================================

@app.route('/api/users', methods=['GET'])
def get_all_users():
    """Get all system users"""
    try:
        user_repo = BaseRepository('Users', 'User_ID')
        users = user_repo.get_all()
        # Filter out sensitive data if needed, but for now return all
        return json_response({'users': users})
    except Exception as e:
        return error_response(str(e), 500)


@app.route('/api/users', methods=['POST'])
def create_user():
    """Create new user"""
    try:
        data = request.get_json()
        required = ['username', 'full_name', 'role', 'password']
        for field in required:
            if field not in data:
                return error_response(f"Missing required field: {field}")
        
        user_repo = BaseRepository('Users', 'User_ID')
        
        # Check if username exists
        existing = user_repo.execute_custom_query("SELECT * FROM Users WHERE Username = ?", (data['username'],))
        if existing:
            return error_response("Username already exists")
            
        # Map frontend 'password' to DB 'Password_Hash'
        data['Password_Hash'] = data.pop('password')
            
        data['created_at'] = datetime.now()
        data['is_active'] = True
        
        new_id = user_repo.add(data)
        return json_response({'message': 'User created', 'user_id': new_id}, 201)
    except Exception as e:
        return error_response(str(e), 500)


@app.route('/api/users/<int:user_id>', methods=['PUT'])
def update_user(user_id):
    """Update user status"""
    try:
        data = request.get_json()
        user_repo = BaseRepository('Users', 'User_ID')
        success = user_repo.update(user_id, data)
        if success:
            return json_response({'message': 'User updated'})
        return error_response("User not found", 404)
    except Exception as e:
        return error_response(str(e), 500)


# ============================================
# Ward Routes
# ============================================

@app.route('/api/wards', methods=['GET'])
def get_all_wards():
    """Get all wards"""
    try:
        # Get wards with bed counts
        ward_repo = BaseRepository('Wards', 'Ward_ID')
        query = """
            SELECT 
                w.Ward_ID,
                w.Ward_Name,
                w.Risk_Level,
                w.Total_Beds as Capacity,
                COUNT(b.Bed_ID) as Current_Beds
            FROM Wards w 
            LEFT JOIN Beds b ON w.Ward_ID = b.Ward_ID 
            GROUP BY w.Ward_ID, w.Ward_Name, w.Risk_Level, w.Total_Beds
        """
        wards = ward_repo.execute_custom_query(query)
        return json_response({'wards': wards})
    except Exception as e:
        return error_response(str(e), 500)


@app.route('/api/wards', methods=['POST'])
def create_ward():
    """Create new ward"""
    try:
        data = request.get_json()
        if 'ward_name' not in data:
            return error_response("Ward Name is required")
            
        ward_repo = BaseRepository('Wards', 'Ward_ID')
        
        # Prepare clean data for database insertion
        db_data = {
            'Ward_Name': data['ward_name'],
            'Risk_Level': data.get('risk_level', 'Low'),
            'Total_Beds': int(data.get('capacity', 0))
        }
            
        new_id = ward_repo.add(db_data)
        return json_response({'message': 'Ward created', 'ward_id': new_id}, 201)
    except Exception as e:
        return error_response(str(e), 500)


@app.route('/api/wards/<int:ward_id>/beds', methods=['GET'])
def get_ward_beds(ward_id):
    """Get beds for a specific ward"""
    try:
        bed_repo = BaseRepository('Beds', 'Bed_ID')
        query = "SELECT * FROM Beds WHERE Ward_ID = ? ORDER BY Bed_Number"
        beds = bed_repo.execute_custom_query(query, (ward_id,))
        return json_response({'beds': beds})
    except Exception as e:
        return error_response(str(e), 500)


# ============================================
# Patient Routes
# ============================================

@app.route('/api/patients', methods=['GET'])
def get_all_patients():
    """Get all patients"""
    try:
        patient_repo = PatientRepository()
        patients = patient_repo.get_all()
        return json_response({'patients': patients})
    except Exception as e:
        return error_response(str(e), 500)


@app.route('/api/patients/<int:patient_id>', methods=['GET'])
def get_patient(patient_id):
    """Get patient by ID with admission details"""
    try:
        patient_repo = PatientRepository()
        patient = patient_repo.get_patient_with_admission(patient_id)
        
        if patient:
            return json_response({'patient': patient})
        else:
            return error_response("Patient not found", 404)
    except Exception as e:
        return error_response(str(e), 500)


@app.route('/api/patients', methods=['POST'])
def create_patient():
    """
    Create new patient
    
    Request Body:
        {
            "mrn_number": "MRN-2025-001",
            "full_name": "Ahmed Ali",
            "dob": "1985-03-15",
            "gender": "M",
            "contact_number": "0300-1234567",
            "infection_status": "Unknown"
        }
    """
    try:
        data = request.get_json()
        
        # Validate required fields
        required = ['full_name', 'dob']
        for field in required:
            if field not in data:
                return error_response(f"Missing required field: {field}")
        
        patient_repo = PatientRepository()
        
        # Auto-generate MRN if not provided
        if 'mrn_number' not in data:
            # Get last MRN and increment
            last_query = "SELECT TOP 1 MRN_Number FROM Patients ORDER BY Patient_ID DESC"
            last = patient_repo.execute_custom_query(last_query)
            if last:
                last_num = int(last[0]['MRN_Number'].split('-')[-1])
                data['mrn_number'] = f"MRN-2025-{str(last_num + 1).zfill(3)}"
            else:
                data['mrn_number'] = "MRN-2025-001"
        
        new_patient_id = patient_repo.add(data)
        
        # Create wristband
        wristband_hash = f"WRIST-QR-{data['mrn_number']}"
        wristband_repo = BaseRepository('Wristbands', 'Wristband_ID')
        wristband_repo.add({
            'Patient_ID': new_patient_id,
            'QR_Hash': wristband_hash,
            'Is_Active': 1,
            'Issued_At': datetime.now()
        })
        
        return json_response({
            'message': 'Patient created successfully',
            'patient_id': new_patient_id,
            'mrn': data['mrn_number'],
            'wristband_code': wristband_hash
        }, 201)
    
    except Exception as e:
        return error_response(str(e), 500)


@app.route('/api/patients/<int:patient_id>', methods=['PUT'])
def update_patient(patient_id):
    """Update patient information"""
    try:
        data = request.get_json()
        patient_repo = PatientRepository()
        
        success = patient_repo.update(patient_id, data)
        
        if success:
            return json_response({'message': 'Patient updated successfully'})
        else:
            return error_response("Patient not found", 404)
    except Exception as e:
        return error_response(str(e), 500)


@app.route('/api/patients/search', methods=['GET'])
def search_patients():
    """Search patients by name or MRN"""
    search_term = request.args.get('q', '')
    
    if not search_term:
        return error_response("Search term required")
    
    try:
        patient_repo = PatientRepository()
        results = patient_repo.search_patients(search_term)
        return json_response({'results': results})
    except Exception as e:
        return error_response(str(e), 500)


@app.route('/api/patients/active', methods=['GET'])
def get_active_patients():
    """Get currently admitted patients"""
    try:
        patient_repo = PatientRepository()
        patients = patient_repo.get_active_patients()
        return json_response({'patients': patients})
    except Exception as e:
        return error_response(str(e), 500)


# ============================================
# Admission Routes
# ============================================

@app.route('/api/admissions', methods=['POST'])
def admit_patient():
    """
    Admit a patient
    
    Request Body:
        {
            "patient_id": 1,
            "bed_id": 3,
            "diagnosis": "COVID-19 suspected"
        }
    """
    try:
        data = request.get_json()
        
        admission_repo = BaseRepository('Admissions', 'Admission_ID')
        bed_repo = BaseRepository('Beds', 'Bed_ID')
        admission_service = AdmissionService(admission_repo, bed_repo)
        
        success, message, admission_id = admission_service.admit_patient(
            patient_id=data['patient_id'],
            bed_id=data['bed_id'],
            diagnosis=data.get('diagnosis')
        )
        
        if success:
            return json_response({
                'message': message,
                'admission_id': admission_id
            }, 201)
        else:
            return error_response(message)
    
    except Exception as e:
        return error_response(str(e), 500)


@app.route('/api/admissions/<int:admission_id>/discharge', methods=['POST'])
def discharge_patient(admission_id):
    """Discharge a patient"""
    try:
        admission_repo = BaseRepository('Admissions', 'Admission_ID')
        bed_repo = BaseRepository('Beds', 'Bed_ID')
        admission_service = AdmissionService(admission_repo, bed_repo)
        
        success, message = admission_service.discharge_patient(admission_id)
        
        if success:
            return json_response({'message': message})
        else:
            return error_response(message)
    
    except Exception as e:
        return error_response(str(e), 500)


# ============================================
# Medicine Routes
# ============================================

@app.route('/api/medicines', methods=['GET'])
def get_all_medicines():
    """Get all medicines"""
    try:
        medicine_repo = MedicineRepository()
        medicines = medicine_repo.get_all()
        return json_response({'medicines': medicines})
    except Exception as e:
        return error_response(str(e), 500)


@app.route('/api/medicines/low-stock', methods=['GET'])
def get_low_stock_medicines():
    """Get medicines with low stock"""
    try:
        medicine_repo = MedicineRepository()
        medicines = medicine_repo.get_low_stock_medicines()
        return json_response({'medicines': medicines})
    except Exception as e:
        return error_response(str(e), 500)


# ============================================
# Prescription Routes
# ============================================

@app.route('/api/prescriptions', methods=['POST'])
def create_prescription():
    """
    Create new prescription
    Request Body:
    {
        "patient_id": 1,
        "doctor_id": 101,
        "items": [
            {
                "medicine_id": 1,
                "dosage": "1-0-1",
                "frequency": "Daily",
                "duration_days": 5
            }
        ],
        "notes": "Take with food"
    }
    """
    try:
        data = request.get_json()
        
        if 'patient_id' not in data or 'items' not in data:
            return error_response("Missing required fields")
            
        prescription_repo = PrescriptionRepository()
        
        # Prepare header data
        header = {
            'Patient_ID': data['patient_id'],
            'Doctor_ID': data.get('doctor_id', 1), # Default to ID 1 if missing
            'Date_Prescribed': datetime.now(),
            'Status': 'Pending'
        }
        
        # Clean items data
        items = []
        for item in data['items']:
            items.append({
                'Medicine_ID': item['medicine_id'],
                'Dosage': item['dosage'],
                'Frequency': item.get('frequency', 'Daily'),
                'Duration_Days': int(item.get('duration_days', 5))
            })
            
        script_id = prescription_repo.create_prescription(header, items)
        
        return json_response({'message': 'Prescription created', 'script_id': script_id}, 201)
    except Exception as e:
        return error_response(str(e), 500)


@app.route('/api/prescriptions/pending', methods=['GET'])
def get_pending_prescriptions():
    """Get all pending prescriptions"""
    try:
        prescription_repo = PrescriptionRepository()
        medicine_repo = MedicineRepository()
        service = PrescriptionService(prescription_repo, medicine_repo)
        
        pending = service.get_pending_prescriptions_detailed()
        print(f"DEBUG PENDING PRESCRIPTIONS: {pending}") # Debug log
        return json_response({'prescriptions': pending})
    except Exception as e:
        return error_response(str(e), 500)


@app.route('/api/prescriptions/dispense', methods=['POST'])
def dispense_prescription():
    """
    Dispense a prescription
    """
    try:
        data = request.get_json()
        script_id = data.get('prescription_id')
        pharmacist_id = data.get('pharmacist_id')
        
        if not script_id:
            return error_response("Prescription ID is required")

        prescription_repo = PrescriptionRepository()
        medicine_repo = MedicineRepository()
        service = PrescriptionService(prescription_repo, medicine_repo)
        
        success, message = service.dispense_prescription(script_id, pharmacist_id)
        
        if success:
            return json_response({'message': message})
        else:
            return error_response(message)
            
    except Exception as e:
        return error_response(str(e), 500)


@app.route('/api/prescriptions/patient/<int:patient_id>', methods=['GET'])
def get_patient_prescriptions(patient_id):
    """Get prescription history"""
    try:
        prescription_repo = PrescriptionRepository()
        history = prescription_repo.get_patient_history(patient_id)
        return json_response({'history': history})
    except Exception as e:
        return error_response(str(e), 500)


# ============================================
# Dashboard Statistics Route
# ============================================

@app.route('/api/dashboard/stats', methods=['GET'])
def get_dashboard_stats():
    """Get dashboard statistics"""
    try:
        patient_repo = PatientRepository()
        admission_repo = BaseRepository('Admissions', 'Admission_ID')
        bed_repo = BaseRepository('Beds', 'Bed_ID')
        
        admission_service = AdmissionService(admission_repo, bed_repo)
        
        stats = {
            'patients': patient_repo.get_patient_statistics(),
            'admissions': admission_service.get_admission_statistics()
        }
        
        return json_response(stats)
    except Exception as e:
        return error_response(str(e), 500)


# ============================================
# Health Check Route
# ============================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """API health check"""
    return json_response({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    })


# ============================================
# Root Route
# ============================================

@app.route('/', methods=['GET'])
def index():
    """Root endpoint to verify API is running"""
    return json_response({
        'message': 'AegisEHR Backend API is running',
        'endpoints': {
            'health_check': '/api/health',
            'dashboard_stats': '/api/dashboard/stats',
            'qr_verify': '/api/qr/verify (POST)',
            'login': '/api/login (POST)'
        }
    })


# ============================================
# Run Application
# ============================================

if __name__ == '__main__':
    print("AegisEHR Backend Starting...")
    print("API running at: http://localhost:5000")
    print("Available endpoints:")
    print("   - POST /api/qr/verify")
    print("   - GET  /api/patients")
    print("   - POST /api/patients")
    print("   - POST /api/admissions")
    print("   - GET  /api/medicines")
    print("   - GET  /api/dashboard/stats")
    
    app.run(debug=True, host='0.0.0.0', port=5000)