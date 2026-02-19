from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db import get_db
from app import crud, schemas

router = APIRouter(prefix="/students", tags=["students"])


@router.post("", response_model=schemas.StudentOut)
def create_student(payload: schemas.StudentCreate, db: Session = Depends(get_db)) -> schemas.StudentOut:
    return crud.create_student(db, payload)


@router.get("", response_model=list[schemas.StudentOut])
def list_students(db: Session = Depends(get_db)) -> list[schemas.StudentOut]:
    return crud.list_students(db)


@router.get("/{student_id}", response_model=schemas.StudentOut)
def get_student(student_id: int, db: Session = Depends(get_db)) -> schemas.StudentOut:
    s = crud.get_student(db, student_id)
    if not s:
        raise HTTPException(status_code=404, detail="Student not found")
    return s
