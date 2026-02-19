from __future__ import annotations

from sqlalchemy.orm import Session

from app import models, schemas


def create_student(db: Session, payload: schemas.StudentCreate) -> schemas.StudentOut:
    s = models.Student(
        first_name=payload.first_name.strip(),
        last_name=payload.last_name.strip(),
        grade=payload.grade.strip(),
    )
    db.add(s)
    db.commit()
    db.refresh(s)
    return s  # FastAPI will convert via response_model


def list_students(db: Session) -> list[schemas.StudentOut]:
    return db.query(models.Student).order_by(models.Student.id.asc()).all()


def get_student(db: Session, student_id: int) -> schemas.StudentOut | None:
    return db.query(models.Student).filter(models.Student.id == student_id).first()
