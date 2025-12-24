from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
import os

# Database configuration - using SQLite for easier setup, can switch to PostgreSQL
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./hospital.db")

# For PostgreSQL, use: postgresql://user:password@localhost/hospital
# DATABASE_URL = "postgresql://user:password@localhost/hospital"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)

