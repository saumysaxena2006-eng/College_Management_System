"""
routers/attendance.py  -  CRUD for attendance (admin) + view own attendance (student).
"""
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, contains_eager

from database import get_db
from deps import get_current_student, require_admin
from models import Attendance, Student, User
from schemas import AttendanceIn, AttendanceOut

router = APIRouter(prefix="/attendance", tags=["Attendance"])

MIN_ATTENDANCE = 75


def attendance_to_dict(item: Attendance) -> dict:
    """Adds student name, percentage and Good/Low status to an attendance row."""
    percentage = round(item.attended_classes * 100 / item.total_classes, 2)
    return {
        "id": item.id,
        "student_id": item.student_id,
        "roll_no": item.student.roll_no,
        "student_name": item.student.name,
        "subject": item.subject,
        "total_classes": item.total_classes,
        "attended_classes": item.attended_classes,
        "percentage": percentage,
        "status": "Good" if percentage >= MIN_ATTENDANCE else "Low",
    }


def check_attendance(data: AttendanceIn):
    if data.attended_classes > data.total_classes:
        raise HTTPException(status_code=400, detail="Attended classes cannot be more than total classes")


# ---------- Student ----------
@router.get("/me", response_model=List[AttendanceOut])
def my_attendance(student: Student = Depends(get_current_student)):
    items = sorted(student.attendance, key=lambda a: a.subject)
    return [attendance_to_dict(a) for a in items]


# ---------- Admin ----------
@router.get("", response_model=List[AttendanceOut])
def list_attendance(student_id: Optional[int] = None,
                    db: Session = Depends(get_db),
                    admin: User = Depends(require_admin)):
    query = db.query(Attendance).join(Student).options(contains_eager(Attendance.student))
    if student_id:
        query = query.filter(Attendance.student_id == student_id)
    items = query.order_by(Student.roll_no, Attendance.subject).all()
    return [attendance_to_dict(a) for a in items]


@router.post("", response_model=AttendanceOut, status_code=201)
def add_attendance(data: AttendanceIn,
                   db: Session = Depends(get_db),
                   admin: User = Depends(require_admin)):
    if db.query(Student).filter(Student.id == data.student_id).first() is None:
        raise HTTPException(status_code=404, detail="Student not found")
    check_attendance(data)

    duplicate = db.query(Attendance).filter(Attendance.student_id == data.student_id,
                                            Attendance.subject == data.subject).first()
    if duplicate:
        raise HTTPException(status_code=400,
                            detail="Attendance for this subject already exists for this student")

    item = Attendance(student_id=data.student_id, subject=data.subject.strip(),
                      total_classes=data.total_classes,
                      attended_classes=data.attended_classes)
    db.add(item)
    db.commit()
    db.refresh(item)
    return attendance_to_dict(item)


@router.put("/{attendance_id}", response_model=AttendanceOut)
def update_attendance(attendance_id: int, data: AttendanceIn,
                      db: Session = Depends(get_db),
                      admin: User = Depends(require_admin)):
    item = db.query(Attendance).filter(Attendance.id == attendance_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    if db.query(Student).filter(Student.id == data.student_id).first() is None:
        raise HTTPException(status_code=404, detail="Student not found")
    check_attendance(data)

    duplicate = db.query(Attendance).filter(Attendance.student_id == data.student_id,
                                            Attendance.subject == data.subject,
                                            Attendance.id != attendance_id).first()
    if duplicate:
        raise HTTPException(status_code=400,
                            detail="Attendance for this subject already exists for this student")

    item.student_id = data.student_id
    item.subject = data.subject.strip()
    item.total_classes = data.total_classes
    item.attended_classes = data.attended_classes
    db.commit()
    db.refresh(item)
    return attendance_to_dict(item)


@router.delete("/{attendance_id}")
def delete_attendance(attendance_id: int,
                      db: Session = Depends(get_db),
                      admin: User = Depends(require_admin)):
    item = db.query(Attendance).filter(Attendance.id == attendance_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Attendance record not found")
    db.delete(item)
    db.commit()
    return {"message": "Attendance deleted successfully"}
