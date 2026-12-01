"""
routers/students.py  -  CRUD for students (admin) + profile and summary (student).
"""
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import or_
from sqlalchemy.orm import Session

from database import get_db
from deps import get_current_student, require_admin
from models import Student, User
from schemas import StudentCreate, StudentOut, StudentSummary, StudentUpdate
from security import hash_password

router = APIRouter(prefix="/students", tags=["Students"])


# ---------- Student: see own data (these must come BEFORE /{student_id}) ----------
@router.get("/me", response_model=StudentOut)
def my_profile(student: Student = Depends(get_current_student)):
    return student


@router.get("/me/summary", response_model=StudentSummary)
def my_summary(student: Student = Depends(get_current_student)):
    total_obtained = sum(m.marks_obtained for m in student.marks)
    total_max = sum(m.max_marks for m in student.marks)
    overall_percentage = round(total_obtained * 100 / total_max, 2) if total_max else 0

    classes = sum(a.total_classes for a in student.attendance)
    attended = sum(a.attended_classes for a in student.attendance)
    overall_attendance = round(attended * 100 / classes, 2) if classes else 0

    return {
        "total_subjects": len(student.marks),
        "total_obtained": total_obtained,
        "total_max": total_max,
        "overall_percentage": overall_percentage,
        "overall_attendance": overall_attendance,
    }


# ---------- Admin: Create / Read / Update / Delete ----------
@router.get("", response_model=List[StudentOut])
def list_students(search: Optional[str] = None,
                  db: Session = Depends(get_db),
                  admin: User = Depends(require_admin)):
    query = db.query(Student)
    if search:
        like = f"%{search}%"
        query = query.filter(or_(Student.name.like(like), Student.roll_no.like(like)))
    return query.order_by(Student.roll_no).all()


@router.get("/{student_id}", response_model=StudentOut)
def get_student(student_id: int,
                db: Session = Depends(get_db),
                admin: User = Depends(require_admin)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return student


@router.post("", response_model=StudentOut, status_code=201)
def create_student(data: StudentCreate,
                   db: Session = Depends(get_db),
                   admin: User = Depends(require_admin)):
    if db.query(User).filter(User.username == data.roll_no).first() \
            or db.query(Student).filter(Student.roll_no == data.roll_no).first():
        raise HTTPException(status_code=400, detail="A student with this roll number already exists")
    if db.query(Student).filter(Student.email == data.email).first():
        raise HTTPException(status_code=400, detail="This email is already used by another student")

    # 1) create the login account (username = roll number)
    user = User(username=data.roll_no, password_hash=hash_password(data.password), role="student")
    db.add(user)
    db.flush()  # gives us user.id without finishing the transaction

    # 2) create the student record
    student = Student(user_id=user.id, roll_no=data.roll_no, name=data.name.strip(),
                      email=data.email, phone=data.phone, department="CSE",
                      semester=data.semester)
    db.add(student)
    db.commit()
    db.refresh(student)
    return student


@router.put("/{student_id}", response_model=StudentOut)
def update_student(student_id: int, data: StudentUpdate,
                   db: Session = Depends(get_db),
                   admin: User = Depends(require_admin)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    email_owner = db.query(Student).filter(Student.email == data.email,
                                           Student.id != student_id).first()
    if email_owner:
        raise HTTPException(status_code=400, detail="This email is already used by another student")

    student.name = data.name.strip()
    student.email = data.email
    student.phone = data.phone
    student.semester = data.semester
    if data.password:
        student.user.password_hash = hash_password(data.password)

    db.commit()
    db.refresh(student)
    return student


@router.delete("/{student_id}")
def delete_student(student_id: int,
                   db: Session = Depends(get_db),
                   admin: User = Depends(require_admin)):
    student = db.query(Student).filter(Student.id == student_id).first()
    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")

    user = student.user
    db.delete(student)   # marks and attendance of the student are deleted too
    db.delete(user)      # and the login account
    db.commit()
    return {"message": "Student deleted successfully"}
