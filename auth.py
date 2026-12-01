"""
routers/auth.py  -  login route.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

import config
from database import get_db
from models import Student, User
from schemas import LoginRequest, StudentCreate, TokenResponse
from security import create_access_token, hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["Login"])


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == data.username).first()

    if user is None or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    if user.role != data.role:
        raise HTTPException(status_code=403, detail=f"This account is not a {data.role} account")

    # Name shown on the dashboard
    name = config.ADMIN_NAME
    if user.role == "student":
        student = db.query(Student).filter(Student.user_id == user.id).first()
        name = student.name if student else user.username

    token = create_access_token(user.id, user.role)
    return {"access_token": token, "token_type": "bearer", "role": user.role, "name": name}


@router.post("/register", status_code=201)
def register(data: StudentCreate, db: Session = Depends(get_db)):
    """Public sign-up for a CSE student. (Admin accounts can never be created here.)"""
    if db.query(User).filter(User.username == data.roll_no).first() \
            or db.query(Student).filter(Student.roll_no == data.roll_no).first():
        raise HTTPException(status_code=400, detail="A student with this roll number already exists")
    if db.query(Student).filter(Student.email == data.email).first():
        raise HTTPException(status_code=400, detail="This email is already registered")

    user = User(username=data.roll_no, password_hash=hash_password(data.password), role="student")
    db.add(user)
    db.flush()

    student = Student(user_id=user.id, roll_no=data.roll_no, name=data.name.strip(),
                      email=data.email, phone=data.phone, department="CSE",
                      semester=data.semester)
    db.add(student)
    db.commit()
    return {"message": "Registration successful. You can now login."}
