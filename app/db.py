# app/db.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from .models import Base

engine = create_engine("sqlite:///dentacrm.db", future=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

def init_db() -> None:
    Base.metadata.create_all(engine)

def get_session():
    db: Session = SessionLocal()
    try:
        yield db
    finally:
        db.close()
