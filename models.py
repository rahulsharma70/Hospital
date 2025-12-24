from sqlalchemy import Column, Integer, String, Date, ForeignKey, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from database import Base

class UserRole(str, enum.Enum):
    PATIENT = "patient"
    PHARMA = "pharma"
    DOCTOR = "doctor"

class AppointmentStatus(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"

class OperationStatus(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"

class Specialty(str, enum.Enum):
    ORTHO = "ortho"
    GYN = "gyn"
    SURGERY = "surgery"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    mobile = Column(String(15), unique=True, nullable=False, index=True)
    role = Column(SQLEnum(UserRole), nullable=False)
    password_hash = Column(String(255), nullable=False)
    address_line1 = Column(String(200))
    address_line2 = Column(String(200))
    address_line3 = Column(String(200))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Pharma Professional fields
    company_name = Column(String(200))
    product1 = Column(String(200))
    product2 = Column(String(200))
    product3 = Column(String(200))
    product4 = Column(String(200))
    
    # Doctor fields
    degree = Column(String(200))
    institute_name = Column(String(200))
    experience1 = Column(String(500))
    experience2 = Column(String(500))
    experience3 = Column(String(500))
    experience4 = Column(String(500))
    
    # Hospital association
    hospital_id = Column(Integer, ForeignKey("hospitals.id"), nullable=True)
    
    # Relationships
    appointments = relationship("Appointment", back_populates="user", foreign_keys="Appointment.user_id")
    operations = relationship("Operation", back_populates="patient", foreign_keys="Operation.patient_id")
    doctor_appointments = relationship("Appointment", back_populates="doctor", foreign_keys="Appointment.doctor_id")
    doctor_operations = relationship("Operation", back_populates="doctor", foreign_keys="Operation.doctor_id")
    hospital = relationship("Hospital", back_populates="users")

class Appointment(Base):
    __tablename__ = "appointments"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    doctor_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    date = Column(Date, nullable=False)
    time_slot = Column(String(20), nullable=False)  # Format: "09:30", "10:00", etc.
    status = Column(SQLEnum(AppointmentStatus), default=AppointmentStatus.PENDING)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="appointments", foreign_keys=[user_id])
    doctor = relationship("User", back_populates="doctor_appointments", foreign_keys=[doctor_id])

class Operation(Base):
    __tablename__ = "operations"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    specialty = Column(SQLEnum(Specialty), nullable=False)
    date = Column(Date, nullable=False)
    doctor_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(SQLEnum(OperationStatus), default=OperationStatus.PENDING)
    notes = Column(String(500))
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    patient = relationship("User", back_populates="operations", foreign_keys=[patient_id])
    doctor = relationship("User", back_populates="doctor_operations", foreign_keys=[doctor_id])

class HospitalStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"

class Hospital(Base):
    __tablename__ = "hospitals"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False)
    email = Column(String(200), nullable=False)
    mobile = Column(String(15), nullable=False)
    address_line1 = Column(String(200))
    address_line2 = Column(String(200))
    address_line3 = Column(String(200))
    city = Column(String(100))
    state = Column(String(100))
    pincode = Column(String(10))
    status = Column(SQLEnum(HospitalStatus), default=HospitalStatus.PENDING)
    registration_date = Column(DateTime, default=datetime.utcnow)
    approved_date = Column(DateTime, nullable=True)
    
    # Relationships
    users = relationship("User", back_populates="hospital")

