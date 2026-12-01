"""
seed.py  -  OPTIONAL. Adds 5 sample CSE students with marks and attendance
so you can see the project working immediately.

Run it once (inside the virtual environment):   python seed.py
"""
from database import SessionLocal
from init_db import init_database
from models import Attendance, Mark, Student, User
from security import hash_password

SUBJECTS = ["Data Structures", "Database Management Systems", "Operating Systems",
            "Discrete Mathematics", "Python Programming"]

# roll_no, name, email, phone, marks (5 subjects), attended classes (5 subjects)
STUDENTS = [
    ("CSE2024001", "Aarav Sharma",  "aarav.sharma@example.com",  "9876543210", [82, 76, 88, 71, 91], [38, 36, 40, 35, 39]),
    ("CSE2024002", "Diya Verma",    "diya.verma@example.com",    "9876543211", [91, 89, 94, 85, 96], [40, 39, 40, 38, 40]),
    ("CSE2024003", "Rohan Gupta",   "rohan.gupta@example.com",   "9876543212", [58, 49, 62, 45, 67], [30, 28, 31, 27, 33]),
    ("CSE2024004", "Ananya Singh",  "ananya.singh@example.com",  "9876543213", [74, 80, 69, 77, 83], [34, 37, 33, 36, 38]),
    ("CSE2024005", "Kabir Saxena",  "kabir.saxena@example.com",  "9876543214", [38, 55, 42, 36, 60], [24, 29, 26, 22, 30]),
]
TOTAL_CLASSES = 40
SAMPLE_PASSWORD = "Student@123"


def main():
    init_database()
    db = SessionLocal()
    try:
        for roll_no, name, email, phone, marks, attended in STUDENTS:
            if db.query(User).filter(User.username == roll_no).first():
                print(f"{roll_no} already exists - skipped")
                continue

            user = User(username=roll_no, password_hash=hash_password(SAMPLE_PASSWORD), role="student")
            db.add(user)
            db.flush()

            student = Student(user_id=user.id, roll_no=roll_no, name=name, email=email,
                              phone=phone, department="CSE", semester=3)
            db.add(student)
            db.flush()

            for subject, mark, present in zip(SUBJECTS, marks, attended):
                db.add(Mark(student_id=student.id, subject=subject, semester=3,
                            marks_obtained=mark, max_marks=100))
                db.add(Attendance(student_id=student.id, subject=subject,
                                  total_classes=TOTAL_CLASSES, attended_classes=present))
            print(f"Added {roll_no} - {name}")
        db.commit()
    finally:
        db.close()
    print(f"\nDone. Student login -> username: roll number (e.g. CSE2024001), password: {SAMPLE_PASSWORD}")


if __name__ == "__main__":
    main()
