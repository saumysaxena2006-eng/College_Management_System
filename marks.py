"""
routers/marks.py  -  CRUD for marks (admin) + view own marks (student).
"""
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, contains_eager

from database import get_db
from deps import get_current_student, require_admin
from models import Mark, Student, User
from schemas import MarkIn, MarkOut

router = APIRouter(prefix="/marks", tags=["Marks"])

PASS_PERCENTAGE = 40


def mark_to_dict(mark: Mark) -> dict:
    """Adds student name, percentage and Pass/Fail to a marks row."""
    percentage = round(mark.marks_obtained * 100 / mark.max_marks, 2)
    return {
        "id": mark.id,
        "student_id": mark.student_id,
        "roll_no": mark.student.roll_no,
        "student_name": mark.student.name,
        "subject": mark.subject,
        "semester": mark.semester,
        "marks_obtained": mark.marks_obtained,
        "max_marks": mark.max_marks,
        "percentage": percentage,
        "result": "Pass" if percentage >= PASS_PERCENTAGE else "Fail",
    }


def check_marks(data: MarkIn):
    if data.marks_obtained > data.max_marks:
        raise HTTPException(status_code=400, detail="Marks obtained cannot be more than maximum marks")


# ---------- Student ----------
@router.get("/me", response_model=List[MarkOut])
def my_marks(student: Student = Depends(get_current_student)):
    marks = sorted(student.marks, key=lambda m: (m.semester, m.subject))
    return [mark_to_dict(m) for m in marks]


# ---------- Admin ----------
@router.get("", response_model=List[MarkOut])
def list_marks(student_id: Optional[int] = None,
               db: Session = Depends(get_db),
               admin: User = Depends(require_admin)):
    query = db.query(Mark).join(Student).options(contains_eager(Mark.student))
    if student_id:
        query = query.filter(Mark.student_id == student_id)
    marks = query.order_by(Student.roll_no, Mark.semester, Mark.subject).all()
    return [mark_to_dict(m) for m in marks]


@router.post("", response_model=MarkOut, status_code=201)
def add_mark(data: MarkIn,
             db: Session = Depends(get_db),
             admin: User = Depends(require_admin)):
    if db.query(Student).filter(Student.id == data.student_id).first() is None:
        raise HTTPException(status_code=404, detail="Student not found")
    check_marks(data)

    duplicate = db.query(Mark).filter(Mark.student_id == data.student_id,
                                      Mark.subject == data.subject,
                                      Mark.semester == data.semester).first()
    if duplicate:
        raise HTTPException(status_code=400,
                            detail="Marks for this subject and semester already exist for this student")

    mark = Mark(student_id=data.student_id, subject=data.subject.strip(),
                semester=data.semester, marks_obtained=data.marks_obtained,
                max_marks=data.max_marks)
    db.add(mark)
    db.commit()
    db.refresh(mark)
    return mark_to_dict(mark)


@router.put("/{mark_id}", response_model=MarkOut)
def update_mark(mark_id: int, data: MarkIn,
                db: Session = Depends(get_db),
                admin: User = Depends(require_admin)):
    mark = db.query(Mark).filter(Mark.id == mark_id).first()
    if mark is None:
        raise HTTPException(status_code=404, detail="Marks record not found")
    if db.query(Student).filter(Student.id == data.student_id).first() is None:
        raise HTTPException(status_code=404, detail="Student not found")
    check_marks(data)

    duplicate = db.query(Mark).filter(Mark.student_id == data.student_id,
                                      Mark.subject == data.subject,
                                      Mark.semester == data.semester,
                                      Mark.id != mark_id).first()
    if duplicate:
        raise HTTPException(status_code=400,
                            detail="Marks for this subject and semester already exist for this student")

    mark.student_id = data.student_id
    mark.subject = data.subject.strip()
    mark.semester = data.semester
    mark.marks_obtained = data.marks_obtained
    mark.max_marks = data.max_marks
    db.commit()
    db.refresh(mark)
    return mark_to_dict(mark)


@router.delete("/{mark_id}")
def delete_mark(mark_id: int,
                db: Session = Depends(get_db),
                admin: User = Depends(require_admin)):
    mark = db.query(Mark).filter(Mark.id == mark_id).first()
    if mark is None:
        raise HTTPException(status_code=404, detail="Marks record not found")
    db.delete(mark)
    db.commit()
    return {"message": "Marks deleted successfully"}
