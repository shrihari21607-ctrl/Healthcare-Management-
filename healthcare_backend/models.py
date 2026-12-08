from sqlalchemy import Column, Integer, String, Date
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
    