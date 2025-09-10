from typing import List, Optional
from datetime import datetime, date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from ..db import get_session
from ..models import Appointment, Patient, Doctor
from ..schemas import AppointmentCreate, AppointmentUpdate, AppointmentRead

router = APIRouter()

@router.get("", response_model=List[AppointmentRead])
def list_appointments(
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    doctor_id: Optional[int] = None,
    status: Optional[str] = None,
    session: Session = Depends(get_session),
):
    stmt = select(Appointment)
    if date_from:
        stmt = stmt.where(Appointment.start_at >= datetime.combine(date_from, datetime.min.time()))
    if date_to:
        stmt = stmt.where(Appointment.start_at <= datetime.combine(date_to, datetime.max.time()))
    if doctor_id:
        stmt = stmt.where(Appointment.doctor_id == doctor_id)
    if status:
        stmt = stmt.where(Appointment.status == status)
    stmt = stmt.order_by(Appointment.start_at.desc())
    return session.exec(stmt).all()

@router.post("", response_model=AppointmentRead)
def create_appointment(payload: AppointmentCreate, session: Session = Depends(get_session)):
    if not session.get(Patient, payload.patient_id):
        raise HTTPException(404, "מטופל לא נמצא")
    if not session.get(Doctor, payload.doctor_id):
        raise HTTPException(404, "רופא לא נמצא")
    a = Appointment(**payload.model_dump(), status="booked")
    session.add(a)
    session.commit()
    session.refresh(a)
    return a

@router.patch("/{appt_id}", response_model=AppointmentRead)
def update_appointment(appt_id: int, patch: AppointmentUpdate, session: Session = Depends(get_session)):
    a = session.get(Appointment, appt_id)
    if not a:
        raise HTTPException(404, "תור לא נמצא")
    for k, v in patch.model_dump(exclude_none=True).items():
        setattr(a, k, v)
    session.add(a)
    session.commit()
    session.refresh(a)
    return a

@router.post("/{appt_id}/confirm", response_model=dict)
def confirm(appt_id: int, session: Session = Depends(get_session)):
    a = session.get(Appointment, appt_id)
    if not a:
        raise HTTPException(404, "תור לא נמצא")
    a.status = "confirmed"
    session.add(a)
    session.commit()
    return {"ok": True}

@router.post("/{appt_id}/arrived", response_model=dict)
def arrived(appt_id: int, session: Session = Depends(get_session)):
    a = session.get(Appointment, appt_id)
    if not a:
        raise HTTPException(404, "תור לא נמצא")
    a.status = "arrived"
    session.add(a)
    session.commit()
    return {"ok": True}

@router.post("/{appt_id}/no_show", response_model=dict)
def no_show(appt_id: int, session: Session = Depends(get_session)):
    a = session.get(Appointment, appt_id)
    if not a:
        raise HTTPException(404, "תור לא נמצא")
    a.status = "no_show"
    session.add(a)
    session.commit()
    return {"ok": True}

@router.post("/{appt_id}/cancel", response_model=dict)
def cancel(appt_id: int, session: Session = Depends(get_session)):
    a = session.get(Appointment, appt_id)
    if not a:
        raise HTTPException(404, "תור לא נמצא")
    a.status = "canceled"
    session.add(a)
    session.commit()
    return {"ok": True}
