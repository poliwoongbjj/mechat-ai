from sqlalchemy.orm import Session
from ..core.database import engine, SessionLocal
from . import models

def create_db_and_tables():
    """Create database tables"""
    models.Base.metadata.create_all(bind=engine)

def init_db() -> None:
    """Initialize the database with tables"""
    create_db_and_tables()
    print("Database tables created successfully!")

if __name__ == "__main__":
    init_db()