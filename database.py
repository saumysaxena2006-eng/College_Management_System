"""
database.py  -  connects FastAPI to MySQL using SQLAlchemy + PyMySQL.
"""
import os

from sqlalchemy import create_engine
from sqlalchemy.engine import URL, make_url
from sqlalchemy.orm import declarative_base, sessionmaker

import config

# Normal case: build the MySQL URL from config.py.
# (URL.create safely handles special characters like @ in the password.)
# You can also set a DATABASE_URL environment variable to use another database.
DATABASE_URL = os.getenv("DATABASE_URL") or URL.create(
    drivername="mysql+pymysql",
    username=config.DB_USER,
    password=config.DB_PASSWORD,
    host=config.DB_HOST,
    port=config.DB_PORT,
    database=config.DB_NAME,
    query={"charset": "utf8mb4"},
)

url = make_url(DATABASE_URL)
extra_args = {"check_same_thread": False} if url.get_backend_name() == "sqlite" else {}

engine = create_engine(url, pool_pre_ping=True, connect_args=extra_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """Gives every request its own database session and closes it afterwards."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
