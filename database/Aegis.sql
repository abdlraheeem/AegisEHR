-- ================================
-- AegisDB - Isolation Ward EHR System
-- ================================

CREATE DATABASE AegisDB;
GO

USE AegisDB;
GO

-- 🧑‍⚕️ Patients Table
CREATE TABLE Patients (
    Patient_ID INT PRIMARY KEY IDENTITY(1,1),
    MRN_Number VARCHAR(20) UNIQUE NOT NULL,
    Full_Name NVARCHAR(100) NOT NULL,
    DOB DATE NOT NULL,
    Gender CHAR(1) CHECK (Gender IN ('M', 'F', 'O')),
    Contact_Number VARCHAR(15),
    Emergency_Contact VARCHAR(15),
    Infection_Status VARCHAR(20) DEFAULT 'Unknown',
    Bill_Status VARCHAR(20) DEFAULT 'Pending',
    Created_At DATETIME DEFAULT GETDATE()
);

-- 🏥 Wards Table
CREATE TABLE Wards (
    Ward_ID INT PRIMARY KEY IDENTITY(1,1),
    Ward_Name NVARCHAR(50) UNIQUE NOT NULL,
    Risk_Level VARCHAR(20) CHECK (Risk_Level IN ('High', 'Medium', 'Low')),
    Total_Beds INT DEFAULT 0
);

-- 🛏 Beds Table
CREATE TABLE Beds (
    Bed_ID INT PRIMARY KEY IDENTITY(1,1),
    Ward_ID INT FOREIGN KEY REFERENCES Wards(Ward_ID),
    Bed_Number VARCHAR(10) NOT NULL,
    Is_Occupied BIT DEFAULT 0,
    UNIQUE(Ward_ID, Bed_Number)
);

-- 🏷 Bed_Tags Table (QR Codes)
CREATE TABLE Bed_Tags (
    Tag_ID INT PRIMARY KEY IDENTITY(1,1),
    Bed_ID INT UNIQUE FOREIGN KEY REFERENCES Beds(Bed_ID),
    QR_String VARCHAR(100) UNIQUE NOT NULL,
    Last_Sanitized DATETIME DEFAULT GETDATE()
);

-- 📥 Admissions Table
CREATE TABLE Admissions (
    Admission_ID INT PRIMARY KEY IDENTITY(1,1),
    Patient_ID INT FOREIGN KEY REFERENCES Patients(Patient_ID),
    Bed_ID INT FOREIGN KEY REFERENCES Beds(Bed_ID),
    Admission_Date DATETIME DEFAULT GETDATE(),
    Discharge_Date DATETIME NULL,
    Diagnosis NVARCHAR(500),
    Status VARCHAR(20) DEFAULT 'Active',
    Created_At DATETIME DEFAULT GETDATE()
);

-- ⌚ Wristbands Table
CREATE TABLE Wristbands (
    Wristband_ID INT PRIMARY KEY IDENTITY(1,1),
    Patient_ID INT FOREIGN KEY REFERENCES Patients(Patient_ID),
    QR_Hash VARCHAR(100) UNIQUE NOT NULL,
    Is_Active BIT DEFAULT 1,
    Issued_At DATETIME DEFAULT GETDATE()
);

-- 💊 Medicines Table
CREATE TABLE Medicines (
    Medicine_ID INT PRIMARY KEY IDENTITY(1,1),
    Commercial_Name NVARCHAR(100) UNIQUE NOT NULL,
    Generic_Name NVARCHAR(100),
    Stock_Quantity INT DEFAULT 0,
    Unit_Price DECIMAL(10,2) DEFAULT 0.00,
    Reorder_Level INT DEFAULT 10
);

-- 🧾 Prescriptions Table
CREATE TABLE Prescriptions (
    Script_ID INT PRIMARY KEY IDENTITY(1,1),
    Patient_ID INT FOREIGN KEY REFERENCES Patients(Patient_ID),
    Doctor_ID INT NOT NULL,
    Date_Prescribed DATETIME DEFAULT GETDATE(),
    Status VARCHAR(20) DEFAULT 'Pending',
    Created_At DATETIME DEFAULT GETDATE()
);

-- 📦 Prescription_Items Table
CREATE TABLE Prescription_Items (
    Item_ID INT PRIMARY KEY IDENTITY(1,1),
    Script_ID INT FOREIGN KEY REFERENCES Prescriptions(Script_ID) ON DELETE CASCADE,
    Medicine_ID INT FOREIGN KEY REFERENCES Medicines(Medicine_ID),
    Dosage NVARCHAR(50) NOT NULL,
    Frequency NVARCHAR(50),
    Duration_Days INT
);

-- ❤️ Vitals_Log Table
CREATE TABLE Vitals_Log (
    Log_ID INT PRIMARY KEY IDENTITY(1,1),
    Patient_ID INT FOREIGN KEY REFERENCES Patients(Patient_ID),
    Nurse_ID INT NOT NULL,
    Temp_Celsius DECIMAL(4,2),
    Heart_Rate INT,
    Blood_Pressure VARCHAR(10),
    Oxygen_Level INT,
    Recorded_At DATETIME DEFAULT GETDATE()
);

-- 🧪 Lab_Reports Table
CREATE TABLE Lab_Reports (
    Report_ID INT PRIMARY KEY IDENTITY(1,1),
    Patient_ID INT FOREIGN KEY REFERENCES Patients(Patient_ID),
    Uploaded_By INT NOT NULL,
    Report_Type NVARCHAR(50),
    File_Path NVARCHAR(255),
    Result_Flag VARCHAR(20) CHECK (Result_Flag IN ('Normal', 'Abnormal', 'Critical')),
    Uploaded_At DATETIME DEFAULT GETDATE()
);

-- 👥 Users Table (For roles)
CREATE TABLE Users (
    User_ID INT PRIMARY KEY IDENTITY(1,1),
    Username NVARCHAR(50) UNIQUE NOT NULL,
    Full_Name NVARCHAR(100) NOT NULL,
    Role VARCHAR(20) CHECK (Role IN ('Admin', 'Doctor', 'Nurse', 'Receptionist', 'Lab', 'Pharmacist', 'Patient')),
    Is_Active BIT DEFAULT 1,
    Created_At DATETIME DEFAULT GETDATE()
);

-- ================================
-- SAMPLE DATA INSERTION
-- ================================

-- Insert Wards
INSERT INTO Wards (Ward_Name, Risk_Level, Total_Beds) VALUES
('ICU Ward A', 'High', 10),
('Isolation Ward B', 'High', 15),
('General Ward C', 'Low', 20);

-- Insert Beds
INSERT INTO Beds (Ward_ID, Bed_Number) VALUES
(1, 'A-101'), (1, 'A-102'), (1, 'A-103'),
(2, 'B-201'), (2, 'B-202'), (2, 'B-203'),
(3, 'C-301'), (3, 'C-302'), (3, 'C-303');

-- Insert Bed Tags (QR Codes)
INSERT INTO Bed_Tags (Bed_ID, QR_String) VALUES
(1, 'BED-QR-A101-XY89Z'), (2, 'BED-QR-A102-AB12C'),
(3, 'BED-QR-A103-CD34E'), (4, 'BED-QR-B201-EF56G'),
(5, 'BED-QR-B202-GH78I'), (6, 'BED-QR-B203-IJ90K');

-- Insert Sample Patients
INSERT INTO Patients (MRN_Number, Full_Name, DOB, Gender, Contact_Number, Infection_Status) VALUES
('MRN-2025-001', 'Ahmed Ali', '1985-03-15', 'M', '0300-1234567', 'COVID-19 Positive'),
('MRN-2025-002', 'Fatima Khan', '1990-07-22', 'F', '0321-9876543', 'TB Suspected'),
('MRN-2025-003', 'Hassan Raza', '1978-11-10', 'M', '0333-5554444', 'MRSA Positive');

-- Insert Wristbands
INSERT INTO Wristbands (Patient_ID, QR_Hash) VALUES
(1, 'WRIST-QR-P001-ABC123XYZ'),
(2, 'WRIST-QR-P002-DEF456UVW'),
(3, 'WRIST-QR-P003-GHI789RST');

-- Insert Medicines
INSERT INTO Medicines (Commercial_Name, Generic_Name, Stock_Quantity, Unit_Price) VALUES
('Panadol', 'Paracetamol', 500, 2.50),
('Augmentin', 'Amoxicillin', 200, 15.00),
('Ventolin', 'Salbutamol', 150, 8.50),
('Nexium', 'Esomeprazole', 100, 12.00);

-- Insert Users
INSERT INTO Users (Username, Full_Name, Role) VALUES
('admin', 'System Administrator', 'Admin'),
('dr_khan', 'Dr. Muhammad Khan', 'Doctor'),
('nurse_sara', 'Nurse Sara Ahmed', 'Nurse'),
('recep_ali', 'Ali Hassan', 'Receptionist'),
('lab_tech', 'Lab Technician', 'Lab'),
('pharm_zain', 'Pharmacist Zain', 'Pharmacist');

GO

-- ================================
-- VERIFICATION QUERIES
-- ================================

PRINT '=== Patients ===';
SELECT * FROM Patients;

PRINT '=== Wards & Beds ===';
SELECT w.Ward_Name, b.Bed_Number, bt.QR_String 
FROM Wards w
JOIN Beds b ON w.Ward_ID = b.Ward_ID
LEFT JOIN Bed_Tags bt ON b.Bed_ID = bt.Bed_ID;

PRINT '=== Wristbands ===';
SELECT p.Full_Name, w.QR_Hash, w.Is_Active 
FROM Patients p
JOIN Wristbands w ON p.Patient_ID = w.Patient_ID;

PRINT '=== Medicines ===';
SELECT * FROM Medicines;

PRINT '=== Users ===';
SELECT * FROM Users;