"""
config.py  -  all settings of the project in ONE place.
Change the values here if your MySQL details are different.
"""
import os

# ---------- MySQL database settings ----------
DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_USER = os.getenv("DB_USER", "data-scientist")
DB_PASSWORD = os.getenv("DB_PASSWORD", "Saumy@123")
DB_NAME = os.getenv("DB_NAME", "college_management_db")

# ---------- JWT (login token) settings ----------
# Change this secret key to any long random text before using it for real.
SECRET_KEY = os.getenv("SECRET_KEY", "college-management-system-secret-key-change-me-2026")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# ---------- Default admin (created automatically on first start) ----------
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "Admin@123"
ADMIN_NAME = "College Admin"
