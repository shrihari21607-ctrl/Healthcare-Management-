from database import SessionLocal
from models import Doctor
from auth import hash_password

db = SessionLocal()

doctor = db.query(Doctor).filter(
    Doctor.username == "priya"
).first()

if doctor:
    new_password = "Priya@123"

    doctor.password_hash = hash_password(new_password)

    db.commit()

    print("Doctor password updated successfully!")

else:
    print("Doctor not found!")

db.close()