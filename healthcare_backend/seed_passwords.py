from database import SessionLocal
from models import Patient, Doctor
from auth import hash_password

db = SessionLocal()

try:
    patient = db.query(Patient).filter(
        Patient.username == "arun"
    ).first()

    doctor = db.query(Doctor).filter(
        Doctor.username == "priya"
    ).first()

    if patient:
        patient.password_hash = hash_password("Patient@123")

    if doctor:
        doctor.password_hash = hash_password("Doctor@123")

    db.commit()

    print("Sample passwords updated successfully")

finally:
    db.close()
    