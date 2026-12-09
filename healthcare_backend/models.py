from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    Text,
    DateTime,
    ForeignKey,
    UniqueConstraint
)
from sqlalchemy.sql import func
from database import Base

class Patient(Base):

    __tablename__ = "patients"

    patient_id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    date_of_birth = Column(Date)
    gender = Column(String(20))
    phone = Column(String(15))
    address = Column(String(255))


class Doctor(Base):

    __tablename__ = "doctors"

    doctor_id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(100), nullable=False)
    specialization = Column(String(100))
    license_number = Column(String(50), unique=True)
    phone = Column(String(15))

class MedicalRecord(Base):

    __tablename__ = "medical_records"

    record_id = Column(Integer, primary_key=True, index=True)

    patient_id = Column(
        Integer,
        ForeignKey("patients.patient_id"),
        nullable=False
    )

    doctor_id = Column(
        Integer,
        ForeignKey("doctors.doctor_id"),
        nullable=False
    )

    visit_date = Column(Date, nullable=False)
    symptoms = Column(Text)
    diagnosis = Column(String(255))
    medication = Column(Text)
    treatment = Column(Text)
    doctor_notes = Column(Text)

    created_at = Column(
        DateTime,
        server_default=func.now()
    )

class DoctorAttendance(Base):

    __tablename__ = "doctor_attendance"

    __table_args__ = (
        UniqueConstraint(
            "doctor_id",
            "attendance_date",
            name="unique_doctor_attendance_per_day"
        ),
    )

    attendance_id = Column(Integer, primary_key=True, index=True)

    doctor_id = Column(
        Integer,
        ForeignKey("doctors.doctor_id"),
        nullable=False,
        index=True
    )

    attendance_date = Column(Date, nullable=False)

    check_in = Column(DateTime, nullable=True)

    check_out = Column(DateTime, nullable=True)

    status = Column(String(20), nullable=False, default="Present")
