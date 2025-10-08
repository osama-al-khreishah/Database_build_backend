from sqlalchemy import create_engine
from models import Base
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
from config import *

# Create database engine using config
engine = create_engine(
    config.DATABASE_URL,
    echo=True
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db() -> Generator[Session, None, None]:
    """Database session dependency for FastAPI"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
Base.metadata.create_all(bind=engine)
def init_db():
    """Create all database tables"""
    from models import Base
    Base.metadata.create_all(bind=engine)