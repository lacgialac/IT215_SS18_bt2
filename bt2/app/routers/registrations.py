from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app import models, schemas

router = APIRouter()


@router.post("/registrations", response_model=schemas.RegistrationResponse, status_code=201)
def create_registration(payload: schemas.RegistrationCreate, db: Session = Depends(get_db)):
    # 1. Sinh viên phải tồn tại
    student = db.query(models.Student).filter(models.Student.id == payload.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Sinh viên không tồn tại")

    # 2. Workshop phải tồn tại
    workshop = db.query(models.Workshop).filter(models.Workshop.id == payload.workshop_id).first()
    if not workshop:
        raise HTTPException(status_code=404, detail="Workshop không tồn tại")

    # 3. Sinh viên phải ACTIVE
    if student.status != "ACTIVE":
        raise HTTPException(status_code=400, detail="Sinh viên không ở trạng thái ACTIVE")

    # 4. Workshop phải OPEN
    if workshop.status != "OPEN":
        raise HTTPException(status_code=400, detail="Workshop không ở trạng thái OPEN")

    # 5. Workshop đã bắt đầu thì không cho đăng ký
    if workshop.start_time <= datetime.now():
        raise HTTPException(status_code=400, detail="Workshop đã bắt đầu, không thể đăng ký")

    # 6. Kiểm tra đã từng đăng ký (kể cả đã hủy) chưa
    existed = (
        db.query(models.Registration)
        .filter(
            models.Registration.student_id == payload.student_id,
            models.Registration.workshop_id == payload.workshop_id,
        )
        .first()
    )

    if existed and existed.status == "REGISTERED":
        raise HTTPException(status_code=400, detail="Sinh viên đã đăng ký workshop này")

    # 7. Kiểm tra số lượng còn trống (chỉ tính REGISTERED)
    current_count = (
        db.query(func.count(models.Registration.id))
        .filter(
            models.Registration.workshop_id == payload.workshop_id,
            models.Registration.status == "REGISTERED",
        )
        .scalar()
    )
    if current_count >= workshop.maximum_participants:
        raise HTTPException(status_code=400, detail="Workshop đã đủ số lượng tham gia")

    # 8. Tạo mới hoặc kích hoạt lại bản ghi đã hủy trước đó
    if existed:
        existed.status = "REGISTERED"
        db.commit()
        db.refresh(existed)
        return existed

    new_registration = models.Registration(
        student_id=payload.student_id,
        workshop_id=payload.workshop_id,
        status="REGISTERED",
    )
    db.add(new_registration)
    db.commit()
    db.refresh(new_registration)
    return new_registration


@router.put("/registrations/{registration_id}", response_model=schemas.RegistrationResponse)
def cancel_registration(registration_id: int, db: Session = Depends(get_db)):
    registration = db.query(models.Registration).filter(
        models.Registration.id == registration_id
    ).first()
    if not registration:
        raise HTTPException(status_code=404, detail="Đăng ký không tồn tại")

    if registration.status == "CANCELLED":
        raise HTTPException(status_code=400, detail="Đăng ký này đã được hủy trước đó")

    registration.status = "CANCELLED"
    db.commit()
    db.refresh(registration)
    return registration


@router.get("/students/{student_id}/workshops", response_model=schemas.StudentWorkshopsResponse)
def get_student_workshops(student_id: int, db: Session = Depends(get_db)):
    student = db.query(models.Student).filter(models.Student.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="Sinh viên không tồn tại")

    workshops = [
        reg.workshop for reg in student.registrations
        if reg.status == "REGISTERED"
    ]

    return schemas.StudentWorkshopsResponse(
        student_id=student.id,
        full_name=student.full_name,
        workshops=workshops,
    )