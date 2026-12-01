"""
init_db.py  -  creates the tables and the default admin account.
Used by main.py on every start and by seed.py.
"""
import config
from database import Base, SessionLocal, engine
import models  # noqa: F401  (importing registers the tables)
from models import User
from security import hash_password


def create_tables():
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as error:
        print("\n[ERROR] Could not connect to the MySQL database.")
        print("  Did you run  database/schema.sql  in MySQL first?")
        print(f"  Host: {config.DB_HOST}:{config.DB_PORT}  Database: {config.DB_NAME}  User: {config.DB_USER}")
        print("  Check these values in backend/config.py\n")
        raise error


def create_default_admin():
    db = SessionLocal()
    try:
        admin = db.query(User).filter(User.username == config.ADMIN_USERNAME).first()
        if admin is None:
            db.add(User(username=config.ADMIN_USERNAME,
                        password_hash=hash_password(config.ADMIN_PASSWORD),
                        role="admin"))
            db.commit()
            print(f"Default admin created -> username: {config.ADMIN_USERNAME}")
    finally:
        db.close()


def init_database():
    create_tables()
    create_default_admin()
