from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from database import get_db
from models import User, UserRole
from schemas import UserCreate, UserLogin, UserResponse, Token
from auth import (
    authenticate_user, create_access_token, get_current_user,
    get_password_hash, get_current_doctor
)
from datetime import timedelta

router = APIRouter(prefix="/api/users", tags=["users"])

@router.post("/register", response_model=UserResponse)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    """Register a new user (patient or pharma)"""
    # Check if mobile already exists
    existing_user = db.query(User).filter(User.mobile == user.mobile).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mobile number already registered"
        )
    
    # Allow all roles to register (including doctors)
    # Create new user
    db_user = User(
        name=user.name,
        mobile=user.mobile,
        role=user.role,
        password_hash=get_password_hash(user.password),
        address_line1=user.address_line1,
        address_line2=user.address_line2,
        address_line3=user.address_line3,
        hospital_id=user.hospital_id,
        # Pharma fields
        company_name=user.company_name if user.role == UserRole.PHARMA else None,
        product1=user.product1 if user.role == UserRole.PHARMA else None,
        product2=user.product2 if user.role == UserRole.PHARMA else None,
        product3=user.product3 if user.role == UserRole.PHARMA else None,
        product4=user.product4 if user.role == UserRole.PHARMA else None,
        # Doctor fields
        degree=user.degree if user.role == UserRole.DOCTOR else None,
        institute_name=user.institute_name if user.role == UserRole.DOCTOR else None,
        experience1=user.experience1 if user.role == UserRole.DOCTOR else None,
        experience2=user.experience2 if user.role == UserRole.DOCTOR else None,
        experience3=user.experience3 if user.role == UserRole.DOCTOR else None,
        experience4=user.experience4 if user.role == UserRole.DOCTOR else None
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.post("/login", response_model=Token)
def login_user(user_credentials: UserLogin, db: Session = Depends(get_db)):
    """Login user and return access token"""
    user = authenticate_user(db, user_credentials.mobile, user_credentials.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect mobile number or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=30 * 24 * 60)
    access_token = create_access_token(
        data={"sub": user.id}, expires_delta=access_token_expires
    )
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": user
    }

@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    """Get current user information"""
    return current_user

@router.post("/register-doctor", response_model=UserResponse)
def register_doctor(
    user: UserCreate,
    db: Session = Depends(get_db),
    admin_user: User = Depends(get_current_doctor)
):
    """Register a new doctor (only accessible by existing doctors)"""
    # Check if mobile already exists
    existing_user = db.query(User).filter(User.mobile == user.mobile).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mobile number already registered"
        )
    
    # Create new doctor
    db_user = User(
        name=user.name,
        mobile=user.mobile,
        role=UserRole.DOCTOR,
        password_hash=get_password_hash(user.password),
        address_line1=user.address_line1,
        address_line2=user.address_line2,
        address_line3=user.address_line3,
        hospital_id=user.hospital_id,
        degree=user.degree,
        institute_name=user.institute_name,
        experience1=user.experience1,
        experience2=user.experience2,
        experience3=user.experience3,
        experience4=user.experience4
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@router.get("/doctors")
def get_all_doctors(db: Session = Depends(get_db)):
    """Get list of all registered doctors"""
    doctors = db.query(User).filter(User.role == UserRole.DOCTOR).all()
    return [{
        "id": d.id, 
        "name": d.name, 
        "mobile": d.mobile,
        "degree": d.degree,
        "institute_name": d.institute_name
    } for d in doctors]

