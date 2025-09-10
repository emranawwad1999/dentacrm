from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, col, func
from ..db import get_session
from ..models import Patient, Appointment, Doctor, Payment
from ..schemas import PatientCreate, PatientUpdate, PatientRead, PatientProfile, AppointmentRow, PaymentRow

router = APIRouter()

@router.get("", response_model=List[PatientRead])
def list_patients(
    q: Optional[str] = Query(default=None, description="search by civil_id/name/phone"),
    session: Session = Depends(get_session),
):
    stmt = select(Patient).where(Patient.archived == False)
    if q:
        q_like = f"%{q}%"
        stmt = stmt.where(
            (Patient.civil_id.like(q_like))
            | (Patient.first_name.like(q_like))
            | (Patient.last_name.like(q_like))
            | (Patient.phone.like(q_like))
        )
    stmt = stmt.order_by(Patient.created_at.desc())
    return session.exec(stmt).all()

@router.post("", response_model=PatientRead)
def create_patient(payload: PatientCreate, session: Session = Depends(get_session)):
    exists = session.exec(select(Patient).where(Patient.civil_id == payload.civil_id)).first()
    if exists:
        raise HTTPException(409, "תעודת זהות קיימת")
    p = Patient(**payload.model_dump())
    session.add(p)
    session.commit()
    session.refresh(p)
    return p

@router.get("/{patient_id}", response_model=PatientRead)
def get_patient(patient_id: int, session: Session = Depends(get_session)):
    p = session.get(Patient, patient_id)
    if not p or p.archived:
        raise HTTPException(404, "מטופל לא נמצא")
    return p

@router.patch("/{patient_id}", response_model=PatientRead)
def update_patient(patient_id: int, patch: PatientUpdate, session: Session = Depends(get_session)):
    p = session.get(Patient, patient_id)
    if not p:
        raise HTTPException(404, "מטופל לא נמצא")
    for k, v in patch.model_dump(exclude_none=True).items():
        setattr(p, k, v)
    session.add(p)
    session.commit()
    session.refresh(p)
    return p

@router.delete("/{patient_id}")
def archive_patient(patient_id: int, session: Session = Depends(get_session)):
    p = session.get(Patient, patient_id)
    if not p:
        raise HTTPException(404, "מטופל לא נמצא")
    p.archived = True
    session.add(p)
    session.commit()
    return {"ok": True}

@router.get("/{patient_id}/profile", response_model=PatientProfile)
def patient_profile(patient_id: int, session: Session = Depends(get_session)):
    p = session.get(Patient, patient_id)
    if not p or p.archived:
        raise HTTPException(404, "מטופל לא נמצא")

    # appointments with doctor name
    appts = session.exec(
        select(
            Appointment.id,
            Appointment.start_at,
            Doctor.name,
            Appointment.service,
            Appointment.price,
            Appointment.status,
        )
        .join(Doctor, Doctor.id == Appointment.doctor_id)
        .where(Appointment.patient_id == patient_id)
        .order_by(Appointment.start_at.desc())
    ).all()

    a_rows = [
        AppointmentRow(
            id=row[0], start_at=row[1], doctor_name=row[2], service=row[3], price=row[4], status=row[5]
        )
        for row in appts
    ]

    pays = session.exec(
        select(
            Payment.id,
            Payment.created_at,
            Payment.method,
            Payment.amount,
            Payment.receipt_no,
            Payment.cheque_no,
            Payment.bank_no,
            Payment.branch_no,
            Payment.account_no,
            Payment.due_date,
        )
        .where(Payment.patient_id == patient_id, Payment.deleted_at.is_(None))
        .order_by(Payment.created_at.desc())
    ).all()

    p_rows = [
        PaymentRow(
            id=r[0],
            created_at=r[1],
            method=r[2],
            amount=r[3],
            receipt_no=r[4],
            cheque_no=r[5],
            bank_no=r[6],
            branch_no=r[7],
            account_no=r[8],
            due_date=r[9],
        )
        for r in pays
    ]

    work_worth = sum(a.price for a in a_rows if a.status != "canceled")
    paid = sum(x.amount for x in p_rows)
    owes = max(work_worth - paid, 0)

    return PatientProfile(
        patient=PatientRead.model_validate(p.__dict__),
        totals={"worth": work_worth, "paid": paid, "owes": owes},
        appointments=a_rows,
        payments=p_rows,
    )
