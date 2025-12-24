from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from database import get_db
from models import Hospital, HospitalStatus
from schemas import HospitalCreate, HospitalResponse
from datetime import datetime
from typing import Optional, List
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os

router = APIRouter(prefix="/api/hospitals", tags=["hospitals"])

# Email configuration
ADMIN_EMAIL = "info@uabiotech.in"
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
SMTP_USER = os.getenv("SMTP_USER", "")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")

def send_hospital_registration_email(hospital_data: dict):
    """Send email to admin for hospital registration approval"""
    try:
        # Create message
        msg = MIMEMultipart()
        msg['From'] = SMTP_USER if SMTP_USER else "noreply@hospitalbooking.com"
        msg['To'] = ADMIN_EMAIL
        msg['Subject'] = f"New Hospital Registration Request: {hospital_data['name']}"
        
        # Create email body
        body = f"""
        New Hospital Registration Request
        
        Hospital Details:
        -----------------
        Name: {hospital_data['name']}
        Email: {hospital_data['email']}
        Mobile: {hospital_data['mobile']}
        Address Line 1: {hospital_data.get('address_line1', 'N/A')}
        Address Line 2: {hospital_data.get('address_line2', 'N/A')}
        Address Line 3: {hospital_data.get('address_line3', 'N/A')}
        City: {hospital_data.get('city', 'N/A')}
        State: {hospital_data.get('state', 'N/A')}
        Pincode: {hospital_data.get('pincode', 'N/A')}
        
        Registration Date: {hospital_data.get('registration_date', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))}
        Hospital ID: {hospital_data.get('id', 'N/A')}
        
        Please review and approve/reject this registration.
        
        To approve, use the hospital ID: {hospital_data.get('id', 'N/A')}
        """
        
        msg.attach(MIMEText(body, 'plain'))
        
        # Send email
        if SMTP_USER and SMTP_PASSWORD:
            server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
            server.starttls()
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(msg)
            server.quit()
            print(f"✓ Email sent to {ADMIN_EMAIL} for hospital registration")
        else:
            # If SMTP not configured, just print (for development)
            print(f"\n{'='*60}")
            print("HOSPITAL REGISTRATION REQUEST")
            print(f"{'='*60}")
            print(body)
            print(f"{'='*60}\n")
            print(f"NOTE: Configure SMTP settings to send emails to {ADMIN_EMAIL}")
            
    except Exception as e:
        print(f"Error sending email: {e}")
        # Don't fail registration if email fails

@router.post("/register", response_model=HospitalResponse)
def register_hospital(
    hospital: HospitalCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """Register a new hospital (requires admin approval)"""
    # Check if email already exists
    existing_hospital = db.query(Hospital).filter(Hospital.email == hospital.email).first()
    if existing_hospital:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Hospital with this email already registered"
        )
    
    # Create hospital
    db_hospital = Hospital(
        name=hospital.name,
        email=hospital.email,
        mobile=hospital.mobile,
        address_line1=hospital.address_line1,
        address_line2=hospital.address_line2,
        address_line3=hospital.address_line3,
        city=hospital.city,
        state=hospital.state,
        pincode=hospital.pincode,
        status=HospitalStatus.PENDING
    )
    db.add(db_hospital)
    db.commit()
    db.refresh(db_hospital)
    
    # Send email notification in background
    hospital_data = {
        "id": db_hospital.id,
        "name": db_hospital.name,
        "email": db_hospital.email,
        "mobile": db_hospital.mobile,
        "address_line1": db_hospital.address_line1,
        "address_line2": db_hospital.address_line2,
        "address_line3": db_hospital.address_line3,
        "city": db_hospital.city,
        "state": db_hospital.state,
        "pincode": db_hospital.pincode,
        "registration_date": db_hospital.registration_date.strftime('%Y-%m-%d %H:%M:%S') if db_hospital.registration_date else None
    }
    background_tasks.add_task(send_hospital_registration_email, hospital_data)
    
    return db_hospital

@router.get("/", response_model=List[HospitalResponse])
def get_hospitals(
    status_filter: Optional[HospitalStatus] = None,
    db: Session = Depends(get_db)
):
    """Get list of hospitals (filtered by status if provided)"""
    query = db.query(Hospital)
    if status_filter:
        query = query.filter(Hospital.status == status_filter)
    hospitals = query.order_by(Hospital.registration_date.desc()).all()
    return hospitals

@router.get("/approved", response_model=List[HospitalResponse])
def get_approved_hospitals(db: Session = Depends(get_db)):
    """Get list of approved hospitals"""
    hospitals = db.query(Hospital).filter(
        Hospital.status == HospitalStatus.APPROVED
    ).order_by(Hospital.name).all()
    return hospitals

@router.put("/{hospital_id}/approve")
def approve_hospital(
    hospital_id: int,
    db: Session = Depends(get_db)
):
    """Approve a hospital registration (admin function)"""
    hospital = db.query(Hospital).filter(Hospital.id == hospital_id).first()
    if not hospital:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hospital not found"
        )
    
    hospital.status = HospitalStatus.APPROVED
    hospital.approved_date = datetime.utcnow()
    db.commit()
    
    return {"message": "Hospital approved successfully", "hospital": hospital}

@router.put("/{hospital_id}/reject")
def reject_hospital(
    hospital_id: int,
    db: Session = Depends(get_db)
):
    """Reject a hospital registration (admin function)"""
    hospital = db.query(Hospital).filter(Hospital.id == hospital_id).first()
    if not hospital:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Hospital not found"
        )
    
    hospital.status = HospitalStatus.REJECTED
    db.commit()
    
    return {"message": "Hospital rejected", "hospital": hospital}

