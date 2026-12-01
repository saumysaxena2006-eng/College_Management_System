"""
models.py  -  the 4 database tables written as Python classes.

  users       -> login accounts (admin + students)
  students    -> student details (one row per student)
  marks       -> subject wise marks of a student
  attendance  -> subject wise attendance of a student
"""
from sqlalchemy import (Column, DateTime, Float, ForeignKey, Integer, String,
                        UniqueConstraint, func)
from sqlalchemy.orm import relationship

from database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(10), nullable=False)          # "admin" or "student"
    created_at = Column(DateTime, server_default=func.now())


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"),
                     unique=True, nullable=False)
    roll_no = Column(String(20), unique=True, nullable=False)
    name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    phone = Column(String(10), nullable=False)
    department = Column(String(20), nullable=False, default="CSE")
    semester = Column(Integer, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    user = relationship("User")
    marks = relationship("Mark", back_populates="student",
                         cascade="all, delete-orphan")
    attendance = relationship("Attendance", back_populates="student",
                              cascade="all, delete-orphan")


class Mark(Base):
    __tablename__ = "marks"
    __table_args__ = (UniqueConstraint("student_id", "subject", "semester",
                                       name="uq_marks_student_subject_sem"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"),
                        nullable=False)
    subject = Column(String(100), nullable=False)
    semester = Column(Integer, nullable=False)
    marks_obtained = Column(Float, nullable=False)
    max_marks = Column(Integer, nullable=False, default=100)

    student = relationship("Student", back_populates="marks")


class Attendance(Base):
    __tablename__ = "attendance"
    __table_args__ = (UniqueConstraint("student_id", "subject",
                                       name="uq_attendance_student_subject"),)

    id = Column(Integer, primary_key=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"),
                        nullable=False)
    subject = Column(String(100), nullable=False)
    total_classes = Column(Integer, nullable=False)
    attended_classes = Column(Integer, nullable=False)

    student = relationship("Student", back_populates="attendance")
