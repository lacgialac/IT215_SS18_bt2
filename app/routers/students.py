from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app import models, schemas

router = APIRouter()


@router.post("/students", response_model=schemas.StudentResponse, status_code=201)
def create_student(payload: schemas.StudentCreate, db: Session = Depends(get_db)):
    existed = db.query(models.Student).filter(
        (models.Student.email == payload.email) |
        (models.Student.student_code == payload.student_code)
    ).first()
    if existed:
        raise HTTPException(status_code=400, detail="student_code hoặc email đã tồn tại")

    student = models.Student(**payload.model_dump())
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


@router.get("/students", response_model=list[schemas.StudentResponse])
def list_students(db: Session = Depends(get_db)):
    return db.query(models.Student).all()