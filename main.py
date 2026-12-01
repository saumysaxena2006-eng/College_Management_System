"""
main.py  -  starts the FastAPI app.

Run it with:   uvicorn main:app --reload
Then open:     http://127.0.0.1:8000        (website)
               http://127.0.0.1:8000/docs   (API testing page)
"""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from init_db import init_database
from routers import attendance, auth, marks, students

FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_database()      # create tables + default admin
    yield


app = FastAPI(title="College Management System", version="1.0.0", lifespan=lifespan)

# Lets the frontend call the API even if it is opened from another port (e.g. VS Code Live Server)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# All API routes start with /api
app.include_router(auth.router, prefix="/api")
app.include_router(students.router, prefix="/api")
app.include_router(marks.router, prefix="/api")
app.include_router(attendance.router, prefix="/api")

# The website itself (must be the LAST line so it does not hide the API routes)
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")
