from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import date, datetime

from database import Base, engine, get_db
from models import Patient, Doctor, DoctorAttendance, MedicalRecord
from auth import (
    hash_password,
    verify_password,
    create_access_token,
    get_current_user
)

app = FastAPI(title="Healthcare Management API")

Base.metadata.create_all(bind=engine)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)


class LoginRequest(BaseModel):
    username: str
    password: str


class PatientCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    full_name: str
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None


class PatientUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[EmailStr] = None
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[str] = None

class MedicalRecordCreate(BaseModel):

    patient_id: int
    visit_date: date
    symptoms: Optional[str] = None
    diagnosis: str
    medication: Optional[str] = None
    treatment: Optional[str] = None
    doctor_notes: Optional[str] = None

def patient_output(patient):
    return {
        "patient_id": patient.patient_id,
        "username": patient.username,
        "email": patient.email,
        "full_name": patient.full_name,
        "date_of_birth": patient.date_of_birth,
        "gender": patient.gender,
        "phone": patient.phone,
        "address": patient.address
    }


@app.get("/")
def home():
    return {"message": "Healthcare Backend is running"}


# LOGIN API


@app.post("/login")
def login(data: LoginRequest, db: Session = Depends(get_db)):

    # Check doctor account first
    doctor = db.query(Doctor).filter(
        Doctor.username == data.username
    ).first()

    if doctor and verify_password(
        data.password, doctor.password_hash
    ):
        token = create_access_token(
            doctor.doctor_id, "doctor"
        )

        return {
            "access_token": token,
            "token_type": "bearer",
            "role": "doctor"
        }

    # Check patient account
    patient = db.query(Patient).filter(
        Patient.username == data.username
    ).first()

    if patient and verify_password(
        data.password, patient.password_hash
    ):
        token = create_access_token(
            patient.patient_id, "patient"
        )

        return {
            "access_token": token,
            "token_type": "bearer",
            "role": "patient"
        }

    raise HTTPException(
        status_code=401,
        detail="Incorrect username or password"
    )




# PATIENT VIEW OWN PROFILE

@app.get("/patients/me")
def patient_profile(
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if user["role"] != "patient":
        raise HTTPException(403, "Patient access only")

    patient = db.query(Patient).filter(
        Patient.patient_id == user["id"]
    ).first()

    if not patient:
        raise HTTPException(404, "Patient not found")

    return patient_output(patient)


# DOCTOR VIEW OWN PROFILE

@app.get("/doctors/me")
def doctor_profile(
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if user["role"] != "doctor":
        raise HTTPException(403, "Doctor access only")

    doctor = db.query(Doctor).filter(
        Doctor.doctor_id == user["id"]
    ).first()

    if not doctor:
        raise HTTPException(404, "Doctor not found")

    return {
        "doctor_id": doctor.doctor_id,
        "username": doctor.username,
        "email": doctor.email,
        "full_name": doctor.full_name,
        "specialization": doctor.specialization,
        "license_number": doctor.license_number,
        "phone": doctor.phone
    }


# DOCTOR VIEW ALL PATIENTS

@app.get("/patients")
def get_patients(
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if user["role"] != "doctor":
        raise HTTPException(403, "Doctor access only")

    patients = db.query(Patient).all()

    return [patient_output(p) for p in patients]


# DOCTOR VIEW ONE PATIENT

@app.get("/patients/{patient_id}")
def get_patient(
    patient_id: int,
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if user["role"] != "doctor":
        raise HTTPException(403, "Doctor access only")

    patient = db.query(Patient).filter(
        Patient.patient_id == patient_id
    ).first()

    if not patient:
        raise HTTPException(404, "Patient not found")

    return patient_output(patient)


# DOCTOR ADD PATIENT

@app.post("/patients")
def add_patient(
    data: PatientCreate,
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if user["role"] != "doctor":
        raise HTTPException(403, "Doctor access only")

    if db.query(Patient).filter(
        (Patient.username == data.username) |
        (Patient.email == data.email)
    ).first():
        raise HTTPException(400, "Username or email already exists")

    patient = Patient(
        username=data.username,
        email=data.email,
        password_hash=hash_password(data.password),
        full_name=data.full_name,
        date_of_birth=data.date_of_birth,
        gender=data.gender,
        phone=data.phone,
        address=data.address
    )

    db.add(patient)
    db.commit()
    db.refresh(patient)

    return patient_output(patient)


# DOCTOR UPDATE PATIENT

@app.put("/patients/{patient_id}")
def update_patient(
    patient_id: int,
    data: PatientUpdate,
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if user["role"] != "doctor":
        raise HTTPException(403, "Doctor access only")

    patient = db.query(Patient).filter(
        Patient.patient_id == patient_id
    ).first()

    if not patient:
        raise HTTPException(404, "Patient not found")

    updates = data.model_dump(exclude_unset=True)

    if "email" in updates and updates["email"] is not None:
        existing = db.query(Patient).filter(
            Patient.email == updates["email"],
            Patient.patient_id != patient_id
        ).first()

        if existing:
            raise HTTPException(400, "Email already exists")

    for key, value in updates.items():
        setattr(patient, key, value)

    db.commit()
    db.refresh(patient)

    return patient_output(patient)


# DOCTOR DELETE PATIENT

@app.delete("/patients/{patient_id}")
def delete_patient(
    patient_id: int,
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if user["role"] != "doctor":
        raise HTTPException(403, "Doctor access only")

    patient = db.query(Patient).filter(
        Patient.patient_id == patient_id
    ).first()

    if not patient:
        raise HTTPException(404, "Patient not found")

    db.delete(patient)
    db.commit()

    return {"message": "Patient deleted successfully"}

# ==========================================
# DOCTOR ATTENDANCE APIs
# ==========================================


def attendance_output(record):
    return {
        "attendance_id": record.attendance_id,
        "doctor_id": record.doctor_id,
        "attendance_date": record.attendance_date.isoformat(),
        "check_in": (
            record.check_in.isoformat()
            if record.check_in else None
        ),
        "check_out": (
            record.check_out.isoformat()
            if record.check_out else None
        ),
        "status": record.status
    }


# DOCTOR CHECK IN

@app.post("/attendance/check-in")
def doctor_check_in(
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if user["role"] != "doctor":
        raise HTTPException(403, "Doctor access only")

    today = date.today()

    existing = db.query(DoctorAttendance).filter(
        DoctorAttendance.doctor_id == user["id"],
        DoctorAttendance.attendance_date == today
    ).first()

    if existing:
        raise HTTPException(
            400,
            "You have already checked in today"
        )

    now = datetime.now()

    record = DoctorAttendance(
        doctor_id=user["id"],
        attendance_date=today,
        check_in=now,
        status="Present"
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "message": "Check-in recorded successfully",
        "attendance": attendance_output(record)
    }


# DOCTOR CHECK OUT

@app.post("/attendance/check-out")
def doctor_check_out(
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if user["role"] != "doctor":
        raise HTTPException(403, "Doctor access only")

    today = date.today()

    record = db.query(DoctorAttendance).filter(
        DoctorAttendance.doctor_id == user["id"],
        DoctorAttendance.attendance_date == today
    ).first()

    if not record:
        raise HTTPException(
            400,
            "Please check in before checking out"
        )

    if record.check_out:
        raise HTTPException(
            400,
            "You have already checked out today"
        )

    record.check_out = datetime.now()

    db.commit()
    db.refresh(record)

    return {
        "message": "Check-out recorded successfully",
        "attendance": attendance_output(record)
    }


# DOCTOR VIEW OWN ATTENDANCE HISTORY

@app.get("/attendance/me")
def get_my_attendance(
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if user["role"] != "doctor":
        raise HTTPException(403, "Doctor access only")

    records = db.query(DoctorAttendance).filter(
        DoctorAttendance.doctor_id == user["id"]
    ).order_by(
        DoctorAttendance.attendance_date.desc()
    ).all()

    return [attendance_output(record) for record in records]


# DOCTOR VIEW MONTHLY ATTENDANCE SUMMARY


@app.get("/attendance/summary")
def attendance_summary(
    year: int,
    month: int,
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if user["role"] != "doctor":
        raise HTTPException(403, "Doctor access only")

    if month < 1 or month > 12:
        raise HTTPException(400, "Month must be between 1 and 12")

    if year < 2000 or year > 2100:
        raise HTTPException(400, "Invalid year")

    records = db.query(DoctorAttendance).filter(
        DoctorAttendance.doctor_id == user["id"],
        DoctorAttendance.attendance_date >= date(year, month, 1),
        DoctorAttendance.attendance_date < (
            date(year + 1, 1, 1)
            if month == 12
            else date(year, month + 1, 1)
        )
    ).all()

    present_days = sum(
        1 for record in records
        if record.status == "Present"
    )

    import calendar

    days_in_month = calendar.monthrange(year, month)[1]

    today = date.today()

    if (year, month) < (today.year, today.month):
        total_days = days_in_month

    elif (year, month) == (today.year, today.month):
        total_days = today.day

    else:
        total_days = 0

    absent_days = max(0, total_days - present_days)

    percentage = (
        round((present_days / total_days) * 100, 2)
        if total_days > 0
        else 0
    )

    return {
        "year": year,
        "month": month,
        "present_days": present_days,
        "absent_days": absent_days,
        "attendance_percentage": percentage
    }
# ADD MEDICAL RECORD

@app.post("/medical-records")
def add_medical_record(
    data: MedicalRecordCreate,
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if user["role"] != "doctor":
        raise HTTPException(403, "Doctor access only")

    patient = db.query(Patient).filter(
        Patient.patient_id == data.patient_id
    ).first()

    if not patient:
        raise HTTPException(404, "Patient not found")

    record = MedicalRecord(
        patient_id=data.patient_id,
        doctor_id=user["id"],
        visit_date=data.visit_date,
        symptoms=data.symptoms,
        diagnosis=data.diagnosis,
        medication=data.medication,
        treatment=data.treatment,
        doctor_notes=data.doctor_notes
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "message": "Medical record added successfully",
        "record_id": record.record_id,
        "patient_id": record.patient_id
    }


# VIEW ALL MEDICAL RECORDS

@app.get("/medical-records")
def get_medical_records(
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if user["role"] != "doctor":
        raise HTTPException(403, "Doctor access only")

    records = db.query(
        MedicalRecord, Patient.full_name
    ).join(
        Patient,
        MedicalRecord.patient_id == Patient.patient_id
    ).order_by(
        MedicalRecord.visit_date.desc()
    ).all()

    return [
        {
            "record_id": record.record_id,
            "patient_id": record.patient_id,
            "patient_name": patient_name,
            "visit_date": record.visit_date,
            "symptoms": record.symptoms,
            "diagnosis": record.diagnosis,
            "medication": record.medication,
            "treatment": record.treatment,
            "doctor_notes": record.doctor_notes
        }
        for record, patient_name in records
    ]


# VIEW MEDICAL RECORDS OF ONE PATIENT

@app.get("/medical-records/{patient_id}")
def get_patient_medical_records(
    patient_id: int,
    user=Depends(get_current_user),
    db: Session = Depends(get_db)
):

    if user["role"] != "doctor":
        raise HTTPException(403, "Doctor access only")

    records = db.query(MedicalRecord).filter(
        MedicalRecord.patient_id == patient_id
    ).order_by(
        MedicalRecord.visit_date.desc()
    ).all()

    return records