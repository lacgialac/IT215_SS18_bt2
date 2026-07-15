from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app import models, schemas

router = APIRouter()


@router.post("/workshops", response_model=schemas.WorkshopResponse, status_code=201)
def create_workshop(payload: schemas.WorkshopCreate, db: Session = Depends(get_db)):
    workshop = models.Workshop(**payload.model_dump())
    db.add(workshop)
    db.commit()
    db.refresh(workshop)
    return workshop


@router.get("/workshops", response_model=list[schemas.WorkshopResponse])
def list_workshops(db: Session = Depends(get_db)):
    return db.query(models.Workshop).all()


@router.get("/workshops/{workshop_id}", response_model=schemas.WorkshopResponse)
def get_workshop(workshop_id: int, db: Session = Depends(get_db)):
    workshop = db.query(models.Workshop).filter(models.Workshop.id == workshop_id).first()
    if not workshop:
        raise HTTPException(status_code=404, detail="Workshop không tồn tại")
    return workshop


@router.get("/workshops/{workshop_id}/students", response_model=schemas.WorkshopStudentsResponse)
def get_workshop_students(workshop_id: int, db: Session = Depends(get_db)):
    workshop = db.query(models.Workshop).filter(models.Workshop.id == workshop_id).first()
    if not workshop:
        raise HTTPException(status_code=404, detail="Workshop không tồn tại")

    students = [
        reg.student for reg in workshop.registrations
        if reg.status == "REGISTERED"
    ]

    return schemas.WorkshopStudentsResponse(
        workshop_id=workshop.id,
        title=workshop.title,
        students=students,
    )