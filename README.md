# AegisEHR - Smart Management System of Isolation Ward In Hospitals

AegisEHR is a lightweight and efficient Electronic Health Record (EHR) and Hospital Management System designed to streamline hospital operations. It manages patient admissions, ward/bed verification, staff authentication, and clinical data tracking.

## 🚀 Features

*   **Role-Based Access Control:** Secure login/logout for hospital staff.
*   **Patient Management:**
    *   Admit and discharge patients.
    *   Search patients by Name or MRN (Medical Record Number).
    *   View comprehensive patient details (Vitals, Medications, Infection Status).
*   **Ward & Bed Management:** Manage wards and bed occupancy.
*   **QR Code Integration:**
    *   Scanning bed/wristband QR codes leads to smart redirects.
    *   **Public View:** Sanitized patient status for visitors/family.
    *   **Clinical View:** Full access for logged-in medical staff.
*   **Medicine & Prescriptions:** Manage medicine inventory and issue prescriptions.
*   **Dashboard:** Real-time overview of active patients and hospital status.

## 🛠️ Tech Stack

*   **Backend:** Python (Flask)
*   **Frontend:** HTML5, CSS3, JavaScript
*   **Database:** Microsoft SQL Server
*   **OS Support:** Windows (Optimized for PowerShell)

## 📋 Prerequisites

*   **Python 3.8+** must be installed and added to your system PATH.
*   **PowerShell** (Standard on Windows).

## ⚙️ Installation & Setup

1.  **Clone the Repository:**
    ```powershell
    git clone <repository-url>
    cd AegisEHR
    ```

2.  **Set Up Backend Environment:**
    Navigate to the backend folder and create a virtual environment (recommended).
    ```powershell
    cd backend
    python -m venv venv
    .\venv\Scripts\activate
    pip install -r requirements.txt
    ```

3.  **Initialize Database:**
    (If required, run the initialization script - check `backend` folder for init scripts like `populate_users.py` if fresh install is needed).

## ▶️ Running the Application

We have provided a convenient PowerShell script to start everything at once.

1.  **Open PowerShell** in the project root directory.
2.  **Run the Start Script:**
    ```powershell
    .\start_app.ps1
    ```

This script will automatically:
*   Start the Backend Server (Flask) on `http://localhost:5000`
*   Start the Frontend Server on `http://localhost:8000`
*   Open your default web browser to the application.

## 🐳 Docker Support (For Cloud/Deployment)

You can containerize the backend for deployment to Azure, AWS, or any cloud provider.

1.  **Build the Image:**
    ```powershell
    docker build -t aegisehr-backend ./backend
    ```

2.  **Run the Container:**
    You must provide database credentials via environment variables.
    ```powershell
    docker run -p 5000:5000 `
      -e DB_SERVER="your-sql-server.database.windows.net" `
      -e DB_NAME="AegisDB" `
      -e DB_USER="your-db-user" `
      -e DB_PASSWORD="your-db-password" `
      aegisehr-backend
    ```

### 🔑 Default Credentials (for testing)

| Role | Username | Password |
| :--- | :--- | :--- |
| **Admin** | `admin` | `admin123` |
| **Doctor** | `doctor` | `doc123` |
| **Nurse** | `nurse` | `nurse123` |
| **Receptionist** | `receptionist` | `rec123` |
| **Pharmacist** | `pharmacist` | `pharma123` |

## 📂 Project Structure

```
AegisEHR/
├── backend/            # Flask API & Business Logic
│   ├── main.py         # Application Entry Point & Routes
│   ├── database/       # Database files
│   ├── populate_users.py # Script to seed initial users
│   └── ...
├── frontend/           # Static Frontend Files
│   ├── index.html      # Landing Page
│   ├── receptionist/   # Receptionist Views
│   ├── clinical/       # Clinical/Doctor Views
│   └── ...
├── start_app.ps1       # One-click startup script
└── README.md           # Project Documentation
```

## 🔒 Security & Privacy

*   **Authentication:** Staff must log in to access sensitive patient data.
*   **Data sanitization:** Publicly accessible views (via QR scan) only show non-sensitive status updates to protect patient privacy.

## 🤝 Contributing

1.  Fork the repository.
2.  Create a feature branch (`git checkout -b feature/AmazingFeature`).
3.  Commit your changes (`git commit -m 'Add some AmazingFeature'`).
4.  Push to the branch (`git push origin feature/AmazingFeature`).
5.  Open a Pull Request.
