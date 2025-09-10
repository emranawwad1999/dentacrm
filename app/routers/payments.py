from typing import List, Optional
from datetime import datetime, date
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from ..db import get_session
from ..models import Payment, Patient, Appointment
from ..schemas import PaymentCreate, PaymentUpdate, PaymentRead

router = APIRouter()

def _validate_payment(p: PaymentCreate):
    if p.method == "card" and not p.receipt_no:
        raise HTTPException(422, "מספר קבלה/חשבונית חובה לכרטיס")
    if p.method == "cheque":
        needed = [p.cheque_no, p.bank_no, p.branch_no, p.account_no, p.due_date]
        if any(v in (None, "",) for v in needed):
            raise HTTPException(422, "שדות צ׳ק חובה")

@router.get("", response_model=List[PaymentRead])
def list_payments(
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    method: Optional[str] = None,
    session: Session = Depends(get_session),
):
    stmt = select(Payment).where(Payment.deleted_at.is_(None))
    if date_from:
        stmt = stmt.where(Payment.created_at >= datetime.combine(date_from, datetime.min.time()))
    if date_to:
        stmt = stmt.where(Payment.created_at <= datetime.combine(date_to, datetime.max.time()))
    if method:
        stmt = stmt.where(Payment.method == method)
    stmt = stmt.order_by(Payment.created_at.desc())
    return session.exec(stmt).all()

@router.post("", response_model=PaymentRead)
def create_payment(payload: PaymentCreate, session: Session = Depends(get_session)):
    if not session.get(Patient, payload.patient_id):
        raise HTTPException(404, "מטופל לא נמצא")
    if payload.appointment_id and not session.get(Appointment, payload.appointment_id):
        raise HTTPException(404, "תור לא נמצא")
    _validate_payment(payload)
    pay = Payment(**payload.model_dump())
    session.add(pay)
    session.commit()
    session.refresh(pay)
    return pay

@router.patch("/{payment_id}", response_model=PaymentRead)
def update_payment(payment_id: int, patch: PaymentUpdate, session: Session = Depends(get_session)):
    pay = session.get(Payment, payment_id)
    if not pay or pay.deleted_at:
        raise HTTPException(404, "תשלום לא נמצא")
    data = patch.model_dump(exclude_none=True)
    tmp = PaymentCreate(patient_id=pay.patient_id, appointment_id=pay.appointment_id, method=data.get("method", pay.method),
                        amount=data.get("amount", pay.amount),
                        receipt_no=data.get("receipt_no", pay.receipt_no),
                        cheque_no=data.get("cheque_no", pay.cheque_no),
                        bank_no=data.get("bank_no", pay.bank_no),
                        branch_no=data.get("branch_no", pay.branch_no),
                        account_no=data.get("account_no", pay.account_no),
                        due_date=data.get("due_date", pay.due_date))
    _validate_payment(tmp)
    for k, v in data.items():
        setattr(pay, k, v)
    pay.updated_at = datetime.utcnow()
    session.add(pay)
    session.commit()
    session.refresh(pay)
    return pay

@router.delete("/{payment_id}")
def soft_delete(payment_id: int, session: Session = Depends(get_session)):
    pay = session.get(Payment, payment_id)
    if not pay or pay.deleted_at:
        raise HTTPException(404, "תשלום לא נמצא")
    pay.deleted_at = datetime.utcnow()
    session.add(pay)
    session.commit()
    return {"ok": True}
