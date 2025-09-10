# app/routers/doctors.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db import get_session
from ..models import Doctor
from ..schemas import DoctorCreate, DoctorRead

router = APIRouter(prefix="/api/doctors", tags=["doctors"])

@router.post("", response_model=DoctorRead)
def create_doctor(payload: DoctorCreate, session: Session = Depends(get_session)):
    d = Doctor(**payload.model_dump())
    session.add(d)
    session.commit()
    session.refresh(d)
    return d

@router.get("", response_model=list[DoctorRead])
def list_doctors(session: Session = Depends(get_session)):
    return session.query(Doctor).all()
