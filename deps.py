"""
deps.py  -  small helper functions FastAPI runs BEFORE a route (dependencies).
They check the JWT token and decide who is allowed to use a route.
"""
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from database import get_db
from models import Student, User
from security import decode_access_token

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Reads the token from the 'Authorization: Bearer <token>' header."""
    if credentials is None:
        raise HTTPException(status_code=401, detail="Please login first")
    try:
        payload = decode_access_token(credentials.credentials)
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise HTTPException(status_code=401, detail="Session expired. Please login again")

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise HTTPException(status_code=401, detail="User no longer exists")
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    """Only admin can use the route."""
    if user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access only")
    return user


def get_current_student(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Student:
    """Only a logged-in student can use the route. Returns the student's row."""
    if user.role != "student":
        raise HTTPException(status_code=403, detail="Student access only")
    student = db.query(Student).filter(Student.user_id == user.id).first()
    if student is None:
        raise HTTPException(status_code=404, detail="Student profile not found")
    return student
