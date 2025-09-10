from __future__ import annotations
from typing import Optional, List
from datetime import datetime, date
from pydantic import BaseModel, EmailStr, field_validator

# ---------- Patients ----------
class PatientCreate(BaseModel):
    civil_id: str
    first_name: str
    last_name: str
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    notes: Optional[str] = None

    @field_validator("civil_id")
    @classmethod
    def _only_digits(cls, v: str) -> str:
        if not v.isdigit():
            raise ValueError("תז חייב להיות מספרי")
        return v

class PatientUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    notes: Optional[str] = None
    archived: Optional[bool] = None

class PatientRead(BaseModel):
    id: int
    civil_id: str
    first_name: str
    last_name: str
    phone: Optional[str]
    email: Optional[str]
    notes: Optional[str]
    created_at: datetime
    archived: bool

# Profile aggregates
class AppointmentRow(BaseModel):
    id: int
    start_at: datetime
    doctor_name: str
    service: str
    price: float
    status: str

class PaymentRow(BaseModel):
    id: int
    created_at: datetime
    method: str
    amount: float
    receipt_no: Optional[str]
    cheque_no: Optional[str]
    bank_no: Optional[str]
    branch_no: Optional[str]
    account_no: Optional[str]
    due_date: Optional[date]

class PatientProfile(BaseModel):
    patient: PatientRead
    totals: dict
    appointments: List[AppointmentRow]
    payments: List[PaymentRow]

# ---------- Doctors ----------
class DoctorCreate(BaseModel):
    name: str
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    specialty: Optional[str] = None

class DoctorUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[EmailStr] = None
    specialty: Optional[str] = None
    archived: Optional[bool] = None

class DoctorRead(BaseModel):
    id: int
    name: str
    phone: Optional[str]
    email: Optional[str]
    specialty: Optional[str]
    created_at: datetime
    archived: bool

# ---------- Appointments ----------
class AppointmentCreate(BaseModel):
    patient_id: int
    doctor_id: int
    service: str
    price: float
    start_at: datetime
    end_at: Optional[datetime] = None

class AppointmentUpdate(BaseModel):
    doctor_id: Optional[int] = None
    service: Optional[str] = None
    price: Optional[float] = None
    start_at: Optional[datetime] = None
    end_at: Optional[datetime] = None
    status: Optional[str] = None

class AppointmentRead(BaseModel):
    id: int
    patient_id: int
    doctor_id: int
    service: str
    price: float
    start_at: datetime
    end_at: Optional[datetime]
    status: str
    created_at: datetime

# ---------- Payments ----------
class PaymentCreate(BaseModel):
    patient_id: int
    appointment_id: Optional[int] = None
    method: str
    amount: float
    receipt_no: Optional[str] = None
    cheque_no: Optional[str] = None
    bank_no: Optional[str] = None
    branch_no: Optional[str] = None
    account_no: Optional[str] = None
    due_date: Optional[date] = None

class PaymentUpdate(BaseModel):
    method: Optional[str] = None
    amount: Optional[float] = None
    receipt_no: Optional[str] = None
    cheque_no: Optional[str] = None
    bank_no: Optional[str] = None
    branch_no: Optional[str] = None
    account_no: Optional[str] = None
    due_date: Optional[date] = None

class PaymentRead(BaseModel):
    id: int
    patient_id: int
    appointment_id: Optional[int]
    method: str
    amount: float
    receipt_no: Optional[str]
    cheque_no: Optional[str]
    bank_no: Optional[str]
    branch_no: Optional[str]
    account_no: Optional[str]
    due_date: Optional[date]
    created_at: datetime
    updated_at: datetime
    deleted_at: Optional[datetime]
