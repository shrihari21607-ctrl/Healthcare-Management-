from auth import verify_password
from database import SessionLocal
from models import Doctor

db = SessionLocal()

doctor = db.query(Doctor).filter(
    Doctor.username == "priya"
).first()

if doctor:
    print("Doctor found:", doctor.full_name)

    result = verify_password("Priya@123", doctor.password_hash)

    print("Password correct:", result)

else:
    print("Doctor not found")

db.close()