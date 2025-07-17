import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.ext.declarative import declarative_base

# Build the path to the database file relative to this file's location
# This ensures it's always created inside the `backend` directory
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
DATABASE_URL = f"sqlite:///{os.path.join(backend_dir, 'novel_database.db')}"

engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

def get_db() -> Session:
    """
    Dependency to get database session.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close() 