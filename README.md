# College Management System

A CRUD website where the **admin** manages CSE students (details, marks, attendance)
and **students** log in to view their own marks and attendance.

| Part       | Technology |
|------------|------------|
| Frontend   | HTML, CSS, JavaScript (JS is used **only** for form validation and fetch API) |
| Backend    | Python, FastAPI, Uvicorn |
| Database   | MySQL with SQLAlchemy + PyMySQL |
| Login      | JWT token (PyJWT) |

---

## Folder structure

```
College_Management_System/
├── setup.bat / setup.sh        <- creates the virtual environment + installs packages
├── run.bat   / run.sh          <- starts the project
├── DATABASE_DETAILS.md         <- database name, host, password, tables, columns
├── database/
│   └── schema.sql              <- creates the database, MySQL user and 4 tables
├── backend/
│   ├── main.py                 <- starts FastAPI, serves the website + API
│   ├── config.py               <- database + JWT settings (edit here if needed)
│   ├── database.py             <- SQLAlchemy engine / session
│   ├── models.py               <- the 4 tables as Python classes
│   ├── schemas.py              <- checks data coming in / going out
│   ├── security.py             <- password hashing + JWT
│   ├── deps.py                 <- "who is logged in / is admin?" checks
│   ├── init_db.py              <- creates tables + default admin
│   ├── seed.py                 <- OPTIONAL sample students
│   ├── requirements.txt
│   └── routers/                <- auth.py, students.py, marks.py, attendance.py
└── frontend/
    ├── index.html, header.html, home.html, login.html
    ├── register.html               <- student sign-up page
    ├── admin.html, admin-marks.html, admin-attendance.html, student.html
    ├── App.css                 <- all styles (your original colours)
    ├── App.js                  <- form validation + fetch API
    └── Home.png, logo.png, icon.png
```

---

## How to run (step by step)

### Step 1 - Install
* **Python 3.10 or newer**
* **MySQL Server** (or XAMPP / MariaDB)

### Step 2 - Create the database (once)
Run `database/schema.sql` as the MySQL **root** user. Any one way:

* Command line: `mysql -u root -p < database/schema.sql`
* MySQL Workbench: File -> Open SQL Script -> run it (lightning button)
* phpMyAdmin (XAMPP): Import tab -> choose `database/schema.sql` -> Go

### Step 3 - Create the virtual environment and install packages (once)
* **Windows:** double-click `setup.bat`
* **Mac / Linux:** `./setup.sh`

Or do it by hand:

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows      (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
```

### Step 4 - (Optional) add 5 sample CSE students
```bash
cd backend
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
python seed.py
```

### Step 5 - Start the project
* **Windows:** double-click `run.bat`
* **Mac / Linux:** `./run.sh`

Or by hand (inside the activated virtual environment, in the `backend` folder):

```bash
uvicorn main:app --reload
```

Now open  **http://127.0.0.1:8000**  in your browser.
API testing page (Swagger): http://127.0.0.1:8000/docs

---

## Logins

| Role    | Username                          | Password      |
|---------|-----------------------------------|---------------|
| Admin   | `admin`                           | `Admin@123`   |
| Student | roll number e.g. `CSE2024001` (after `python seed.py`) | `Student@123` |

On the login page choose **Student** or **Admin** to match the account.

---

## What each user can do

**Admin** (3 tabs)
* **Students** - add, edit, delete, search students. Setting a password creates the student's login.
* **Marks** - add, edit, delete subject marks (Pass / Fail is worked out automatically).
* **Attendance** - add, edit, delete subject attendance (Good / Low is worked out automatically).

**Student**
* Can **register** by themselves from the Register button (roll number, name, email, phone, semester, password), then log in.
  The admin can also add students manually. Marks and attendance are always entered by the admin.
* Sees profile, total marks, overall percentage, overall attendance,
  subject wise marks and subject wise attendance (read only).

---

## API summary (all start with `/api`)

| Method | URL | Who | What |
|--------|-----|-----|------|
| POST | `/auth/login` | everyone | returns the JWT token |
| POST | `/auth/register` | everyone | student sign-up (never creates an admin) |
| GET / POST | `/students` | admin | list (`?search=`) / add |
| GET / PUT / DELETE | `/students/{id}` | admin | one student |
| GET | `/students/me`, `/students/me/summary` | student | own profile + totals |
| GET / POST | `/marks` | admin | list (`?student_id=`) / add |
| PUT / DELETE | `/marks/{id}` | admin | update / delete |
| GET | `/marks/me` | student | own marks |
| GET / POST | `/attendance` | admin | list (`?student_id=`) / add |
| PUT / DELETE | `/attendance/{id}` | admin | update / delete |
| GET | `/attendance/me` | student | own attendance |

---

## Changes made to your original files
* `Index.html` is now `index.html` (lowercase) so it also works on Linux servers.
* The **Register** button is kept and now works: new `register.html` page + `/api/auth/register` backend route. A "New Student? Register" button was also added to the home page.
* Navigation buttons are now plain styled links (a `<button>` inside an `<a>` is not valid HTML).
* The old global `h2` / `p` / `button` CSS rules were scoped to classes so they don't affect tables and forms.
  Your colours are unchanged.

## Troubleshooting
| Problem | Fix |
|---------|-----|
| `Unknown database` / `Access denied` | Run `database/schema.sql` (Step 2) and check `backend/config.py` |
| `cryptography package is required` | `pip install cryptography` (already in requirements.txt) |
| `Cannot connect to the server` on the website | The backend is not running - start it with `run.bat` |
| Port 8000 is busy | `uvicorn main:app --reload --port 8001` and open that port |
| Want to use another MySQL password | Edit `DB_PASSWORD` in `backend/config.py` |

## Before real use
Change `SECRET_KEY` in `backend/config.py`, change the admin password, and replace
`allow_origins=["*"]` in `main.py` with your own website address.
