from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, EmailStr


# ---------- Student ----------
class StudentCreate(BaseModel):
    student_code: str
    full_name: str
    email: EmailStr
    status: Optional[str] = "ACTIVE"


class StudentResponse(BaseModel):
    id: int
    student_code: str
    full_name: str
    email: EmailStr
    status: str

    class Config:
        from_attributes = True


# ---------- Workshop ----------
class WorkshopCreate(BaseModel):
    title: str
    description: Optional[str] = None
    maximum_participants: int
    status: Optional[str] = "OPEN"
    start_time: datetime


class WorkshopResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    maximum_participants: int
    status: str
    start_time: datetime

    class Config:
        from_attributes = True


# ---------- Registration ----------
class RegistrationCreate(BaseModel):
    student_id: int
    workshop_id: int


class RegistrationResponse(BaseModel):
    id: int
    student_id: int
    workshop_id: int
    registered_at: datetime
    status: str

    class Config:
        from_attributes = True


# ---------- Nested response ----------
class WorkshopBrief(BaseModel):
    id: int
    title: str
    start_time: datetime

    class Config:
        from_attributes = True


class StudentWorkshopsResponse(BaseModel):
    student_id: int
    full_name: str
    workshops: List[WorkshopBrief]


class StudentBrief(BaseModel):
    id: int
    full_name: str
    email: EmailStr

    class Config:
        from_attributes = True


class WorkshopStudentsResponse(BaseModel):
    workshop_id: int
    title: str
    students: List[StudentBrief]