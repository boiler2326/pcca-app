from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import get_db
from app.models_tuition import Invoice, Payment, TuitionPlan
from app.schemas.tuition import (
    GenerateInvoicesIn,
    InvoiceOut,
    PaymentCreate,
    PaymentOut,
    TuitionPlanCreate,
    TuitionPlanOut,
)
from app.security import require_api_key

router = APIRouter(
    prefix="/tuition",
    tags=["tuition"],
    dependencies=[Depends(require_api_key)],
)

def _month_add(d: date, months: int) -> date:
    y = d.year + (d.month - 1 + months) // 12
    m = (d.month - 1 + months) % 12 + 1
    import calendar
    last = calendar.monthrange(y, m)[1]
    day = min(d.day, last)
    return date(y, m, day)


@router.get("/students/{student_id}/plan", response_model=TuitionPlanOut)
def get_plan(student_id: int, db: Session = Depends(get_db)) -> TuitionPlan:
    plan = db.execute(
        select(TuitionPlan).where(TuitionPlan.student_id == student_id).order_by(TuitionPlan.id.desc())
    ).scalars().first()
    if not plan:
        raise HTTPException(status_code=404, detail="No tuition plan for student")
    return plan


@router.post("/students/{student_id}/plan", response_model=TuitionPlanOut)
def create_plan(student_id: int, payload: TuitionPlanCreate, db: Session = Depends(get_db)) -> TuitionPlan:
    plan = TuitionPlan(
        student_id=student_id,
        school_year=payload.school_year,
        annual_amount=payload.annual_amount,
        billing_frequency=payload.billing_frequency,
        installments=payload.installments,
        start_date=payload.start_date,
        notes=payload.notes,
    )
    db.add(plan)
    db.commit()
    db.refresh(plan)
    return plan


@router.post("/students/{student_id}/invoices/generate", response_model=list[InvoiceOut])
def generate_invoices(student_id: int, payload: GenerateInvoicesIn, db: Session = Depends(get_db)) -> list[Invoice]:
    plan = db.execute(
        select(TuitionPlan).where(TuitionPlan.student_id == student_id).order_by(TuitionPlan.id.desc())
    ).scalars().first()
    if not plan:
        raise HTTPException(status_code=404, detail="No tuition plan for student")

    existing = db.execute(select(Invoice).where(Invoice.tuition_plan_id == plan.id)).scalars().first()
    if existing:
        raise HTTPException(status_code=409, detail="Invoices already exist for this tuition plan")

    per = (Decimal(plan.annual_amount) / Decimal(plan.installments)).quantize(Decimal("0.01"))

    invoices: list[Invoice] = []
    for i in range(payload.count):
        due = _month_add(plan.start_date, i)
        label = due.strftime("%b %Y")
        inv = Invoice(
            tuition_plan_id=plan.id,
            period_label=label,
            due_date=due,
            amount_due=per,
            status="open",
        )
        db.add(inv)
        invoices.append(inv)

    db.commit()
    for inv in invoices:
        db.refresh(inv)
    return invoices


@router.get("/students/{student_id}/invoices", response_model=list[InvoiceOut])
def list_invoices(student_id: int, db: Session = Depends(get_db)) -> list[Invoice]:
    plan = db.execute(
        select(TuitionPlan).where(TuitionPlan.student_id == student_id).order_by(TuitionPlan.id.desc())
    ).scalars().first()
    if not plan:
        return []
    return list(
        db.execute(select(Invoice).where(Invoice.tuition_plan_id == plan.id).order_by(Invoice.due_date.asc()))
        .scalars()
        .all()
    )


@router.post("/invoices/{invoice_id}/payments", response_model=PaymentOut)
def add_payment(invoice_id: int, payload: PaymentCreate, db: Session = Depends(get_db)) -> Payment:
    inv = db.get(Invoice, invoice_id)
    if not inv:
        raise HTTPException(status_code=404, detail="Invoice not found")
    if inv.status == "void":
        raise HTTPException(status_code=409, detail="Invoice is void")

    pay = Payment(invoice_id=invoice_id, amount=payload.amount, method=payload.method, note=payload.note)
    db.add(pay)
    db.flush()

    total = sum([Decimal(p.amount) for p in inv.payments] + [Decimal(payload.amount)])
    if total >= Decimal(inv.amount_due):
        inv.status = "paid"

    db.commit()
    db.refresh(pay)
    return pay
