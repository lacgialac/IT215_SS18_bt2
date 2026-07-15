from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    student_code = Column(String(50), unique=True, nullable=False, index=True)
    full_name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    status = Column(String(20), nullable=False, default="ACTIVE")  # ACTIVE | INACTIVE

    registrations = relationship("Registration", back_populates="student")


class Workshop(Base):
    __tablename__ = "workshops"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    description = Column(String(1000), nullable=True)
    maximum_participants = Column(Integer, nullable=False)
    status = Column(String(20), nullable=False, default="OPEN")  # OPEN | CLOSED | CANCELLED
    start_time = Column(DateTime, nullable=False)

    registrations = relationship("Registration", back_populates="workshop")


class Registration(Base):
    __tablename__ = "registrations"
    __table_args__ = (
        UniqueConstraint("student_id", "workshop_id", name="uq_student_workshop"),
    )

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id"), nullable=False)
    workshop_id = Column(Integer, ForeignKey("workshops.id"), nullable=False)
    registered_at = Column(DateTime, server_default=func.now())
    status = Column(String(20), nullable=False, default="REGISTERED")  # REGISTERED | CANCELLED

    student = relationship("Student", back_populates="registrations")
    workshop = relationship("Workshop", back_populates="registrations")