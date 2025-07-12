from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "sqlite:///./novel_database.db"

engine = create_engine(
    DATABASE_URL, 
    # The connect_args is needed only for SQLite.
    # It's to ensure that a single thread handles all requests to prevent issues.
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base() 