from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from pydantic import BaseModel, Field


class TuitionPlanCreate(BaseModel):
    school_year: str = Field(..., min_length=4, max_length=9)
    annual_amount: Decimal = Field(..., ge=0)
    billing_frequency: str = Field("monthly", min_length=3, max_length=20)
    installments: int = Field(10, ge=1, le=24)
    start_date: date
    notes: str = ""


class TuitionPlanOut(BaseModel):
    id: int
    student_id: int
    school_year: str
    annual_amount: Decimal
    billing_frequency: str
    installments: int
    start_date: date
    notes: str

    class Config:
        from_attributes = True


class InvoiceOut(BaseModel):
    id: int
    tuition_plan_id: int
    period_label: str
    due_date: date
    amount_due: Decimal
    status: str

    class Config:
        from_attributes = True


class GenerateInvoicesIn(BaseModel):
    count: int = Field(10, ge=1, le=24)


class PaymentCreate(BaseModel):
    amount: Decimal = Field(..., gt=0)
    method: str = Field("cash", min_length=3, max_length=30)
    note: str = ""


class PaymentOut(BaseModel):
    id: int
    invoice_id: int
    paid_at: datetime
    amount: Decimal
    method: str
    note: str

    class Config:
        from_attributes = True
