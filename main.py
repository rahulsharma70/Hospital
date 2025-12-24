from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database import get_db, init_db
from routers import users, appointments, operations, hospitals
from models import User, UserRole
from auth import get_current_user, get_password_hash
from datetime import datetime, timedelta
from contextlib import asynccontextmanager
import os

# Initialize default doctor account on startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown events"""
    # Startup
    try:
        init_db()
        db = next(get_db())
        try:
            # Check if any doctor exists
            existing_doctor = db.query(User).filter(User.role == UserRole.DOCTOR).first()
            if not existing_doctor:
                # Create default doctor
                default_doctor = User(
                    name="Dr. Admin",
                    mobile="9999999999",
                    role=UserRole.DOCTOR,
                    password_hash=get_password_hash("admin123"),
                    address_line1="Hospital Main Building"
                )
                db.add(default_doctor)
                db.commit()
                print("✓ Default doctor created: Mobile: 9999999999, Password: admin123")
        except Exception as e:
            print(f"Warning: Could not create default doctor: {e}")
        finally:
            db.close()
    except Exception as e:
        print(f"Warning: Database initialization issue: {e}")
    
    yield
    
    # Shutdown (if needed)
    pass

# Initialize FastAPI app
app = FastAPI(
    title="Hospital Booking System",
    description="Hospital appointment and operation booking system",
    version="1.0.0",
    lifespan=lifespan
)

# Mount static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# Include routers
app.include_router(users.router)
app.include_router(appointments.router)
app.include_router(operations.router)
app.include_router(hospitals.router)

# Store session tokens (in production, use Redis or database)
user_sessions = {}

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Home page"""
    return templates.TemplateResponse("index.html", {
        "request": request,
        "user": None,
        "now": datetime.now,
        "timedelta": timedelta
    })

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Login page"""
    return templates.TemplateResponse("login.html", {
        "request": request,
        "user": None,
        "now": datetime.now,
        "timedelta": timedelta
    })

@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    """Registration page"""
    return templates.TemplateResponse("register.html", {
        "request": request,
        "user": None,
        "now": datetime.now,
        "timedelta": timedelta
    })

@app.get("/register-hospital", response_class=HTMLResponse)
async def register_hospital_page(request: Request):
    """Hospital registration page"""
    return templates.TemplateResponse("register_hospital.html", {
        "request": request,
        "user": None,
        "now": datetime.now,
        "timedelta": timedelta
    })

@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, current_user: User = Depends(get_current_user)):
    """User dashboard"""
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "user": current_user,
        "now": datetime.now,
        "timedelta": timedelta
    })

@app.get("/doctor-dashboard", response_class=HTMLResponse)
async def doctor_dashboard(request: Request, current_user: User = Depends(get_current_user)):
    """Doctor dashboard"""
    if current_user.role != UserRole.DOCTOR:
        raise HTTPException(status_code=403, detail="Doctor access required")
    return templates.TemplateResponse("doctor_dashboard.html", {
        "request": request,
        "user": current_user,
        "now": datetime.now,
        "timedelta": timedelta
    })

@app.get("/book-appointment", response_class=HTMLResponse)
async def book_appointment_page(request: Request, current_user: User = Depends(get_current_user)):
    """Book appointment page"""
    return templates.TemplateResponse("book_appointment.html", {
        "request": request,
        "user": current_user,
        "now": datetime.now,
        "timedelta": timedelta
    })

@app.get("/book-operation", response_class=HTMLResponse)
async def book_operation_page(request: Request, current_user: User = Depends(get_current_user)):
    """Book operation page"""
    return templates.TemplateResponse("book_operation.html", {
        "request": request,
        "user": current_user,
        "now": datetime.now,
        "timedelta": timedelta
    })

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

