
from database import SessionLocal
from models import Patient, Doctor
from auth import verify_password

db = SessionLocal()

username = "priya"
password = "Priya@123"

patient = db.query(Patient).filter(
    Patient.username == username
).first()

doctor = db.query(Doctor).filter(
    Doctor.username == username
).first()

print("Patient account found:", patient is not None)
print("Doctor account found:", doctor is not None)

if patient:
    print(
        "Patient password correct:",
        verify_password(password, patient.password_hash)
    )

if doctor:
    print(
        "Doctor password correct:",
        verify_password(password, doctor.password_hash)
    )

db.close()
