from typing import List, Tuple
from datetime import date, datetime, timedelta
from fastapi import APIRouter, Depends
from sqlmodel import Session, select, func
from ..db import get_session
from ..models import Appointment, Payment

router = APIRouter()

class DayCountOut(dict):
    date: date
    count: int

@router.get("/appointments/heatmap")
def appointments_heatmap(start: date, end: date, session: Session = Depends(get_session)):
    inclusive_end = end + timedelta(days=1)
    q = (
        select(func.date(Appointment.start_at).label("d"), func.count(Appointment.id))
        .where(
            Appointment.start_at >= start,
            Appointment.start_at < inclusive_end,
            Appointment.status.in_(("booked", "confirmed", "arrived", "no_show")),
        )
        .group_by("d")
        .order_by("d")
    )
    rows: List[Tuple[str, int]] = session.exec(q).all()
    out = []
    for d, c in rows:
        if isinstance(d, str):
            d = datetime.strptime(d, "%Y-%m-%d").date()
        out.append({"date": d, "count": c})
    return out

@router.get("/kpis")
def kpis(start: date, end: date, session: Session = Depends(get_session)):
    inclusive_end = end + timedelta(days=1)
    worth = session.exec(
        select(func.coalesce(func.sum(Appointment.price), 0.0)).where(
            Appointment.start_at >= start,
            Appointment.start_at < inclusive_end,
            Appointment.status != "canceled",
        )
    ).one()
    paid = session.exec(
        select(func.coalesce(func.sum(Payment.amount), 0.0)).where(
            Payment.created_at >= start,
            Payment.created_at < inclusive_end,
            Payment.deleted_at.is_(None),
        )
    ).one()
    return {"worth": float(worth or 0.0), "paid": float(paid or 0.0), "owed": max(float(worth or 0.0) - float(paid or 0.0), 0.0)}
