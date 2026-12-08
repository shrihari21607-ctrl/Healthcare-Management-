from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import date

from database import Base, engine, get_db
from models import Patient, Doctor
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
    