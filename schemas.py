"""
schemas.py  -  describes the JSON data that comes IN to the API and goes OUT.
Pydantic checks the incoming data automatically (length, pattern, range ...).
"""
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

EMAIL_PATTERN = r"^[^\s@]+@[^\s@]+\.[^\s@]+$"


# ---------------- Login ----------------
class LoginRequest(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6, max_length=100)
    role: Literal["student", "admin"]


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    name: str


# ---------------- Students ----------------
class StudentCreate(BaseModel):
    roll_no: str = Field(pattern=r"^[A-Za-z0-9]{3,20}$")
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(pattern=EMAIL_PATTERN, max_length=100)
    phone: str = Field(pattern=r"^[0-9]{10}$")
    semester: int = Field(ge=1, le=8)
    password: str = Field(min_length=6, max_length=100)


class StudentUpdate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(pattern=EMAIL_PATTERN, max_length=100)
    phone: str = Field(pattern=r"^[0-9]{10}$")
    semester: int = Field(ge=1, le=8)
    password: Optional[str] = Field(default=None, min_length=6, max_length=100)  # leave out to keep old password


class StudentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    roll_no: str
    name: str
    email: str
    phone: str
    department: str
    semester: int


class StudentSummary(BaseModel):
    total_subjects: int
    total_obtained: float
    total_max: int
    overall_percentage: float
    overall_attendance: float


# ---------------- Marks ----------------
class MarkIn(BaseModel):
    student_id: int
    subject: str = Field(min_length=2, max_length=100)
    semester: int = Field(ge=1, le=8)
    marks_obtained: float = Field(ge=0)
    max_marks: int = Field(default=100, gt=0, le=1000)


class MarkOut(BaseModel):
    id: int
    student_id: int
    roll_no: str
    student_name: str
    subject: str
    semester: int
    marks_obtained: float
    max_marks: int
    percentage: float
    result: str


# ---------------- Attendance ----------------
class AttendanceIn(BaseModel):
    student_id: int
    subject: str = Field(min_length=2, max_length=100)
    total_classes: int = Field(ge=1, le=1000)
    attended_classes: int = Field(ge=0, le=1000)


class AttendanceOut(BaseModel):
    id: int
    student_id: int
    roll_no: str
    student_name: str
    subject: str
    total_classes: int
    attended_classes: int
    percentage: float
    status: str
