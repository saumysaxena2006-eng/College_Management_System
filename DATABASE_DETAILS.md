# Database Details

## Connection details

| Item            | Value                       |
|-----------------|-----------------------------|
| DBMS            | MySQL (MariaDB / XAMPP also works) |
| Database name   | `college_management_db`     |
| Host name       | `localhost`                 |
| Port            | `3306`                      |
| Username        | `college_user`              |
| Password        | `College@123`               |
| Python driver   | PyMySQL (`mysql+pymysql://`) |
| Character set   | utf8mb4                     |

These values are created by `database/schema.sql` and read by `backend/config.py`.
If your MySQL details are different, change them in `backend/config.py`
(or set the environment variables `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`).

SQLAlchemy connection URL used by the project:

    mysql+pymysql://college_user:College%40123@localhost:3306/college_management_db

(`@` in a password is written as `%40` inside a URL; the code does this automatically.)

## Default login accounts

| Role    | Username      | Password       | Created by              |
|---------|---------------|----------------|-------------------------|
| Admin   | `admin`       | `Admin@123`    | automatically on first start |
| Student | roll number, e.g. `CSE2024001` | `Student@123` | `python seed.py` (optional sample data) |

Students you add from the Admin page log in with **roll number + the password you set**.

## Tables (4)

### 1. `users`  -  login accounts
| Column          | Type          | Notes                          |
|-----------------|---------------|--------------------------------|
| id              | INT           | Primary key, auto increment    |
| username        | VARCHAR(50)   | Unique (admin / roll number)   |
| password_hash   | VARCHAR(255)  | Hashed password (never plain)  |
| role            | VARCHAR(10)   | `admin` or `student`           |
| created_at      | DATETIME      | Default current time           |

### 2. `students`  -  student details
| Column      | Type          | Notes                                   |
|-------------|---------------|-----------------------------------------|
| id          | INT           | Primary key, auto increment             |
| user_id     | INT           | Foreign key -> `users.id` (unique), ON DELETE CASCADE |
| roll_no     | VARCHAR(20)   | Unique                                  |
| name        | VARCHAR(100)  |                                         |
| email       | VARCHAR(100)  | Unique                                  |
| phone       | VARCHAR(10)   | 10 digits                               |
| department  | VARCHAR(20)   | Default `CSE`                           |
| semester    | INT           | 1 to 8                                  |
| created_at  | DATETIME      | Default current time                    |

### 3. `marks`  -  subject wise marks
| Column          | Type          | Notes                                   |
|-----------------|---------------|-----------------------------------------|
| id              | INT           | Primary key, auto increment             |
| student_id      | INT           | Foreign key -> `students.id`, ON DELETE CASCADE |
| subject         | VARCHAR(100)  |                                         |
| semester        | INT           | 1 to 8                                  |
| marks_obtained  | FLOAT         |                                         |
| max_marks       | INT           | Default 100                             |

Unique together: (`student_id`, `subject`, `semester`)

### 4. `attendance`  -  subject wise attendance
| Column            | Type          | Notes                                   |
|-------------------|---------------|-----------------------------------------|
| id                | INT           | Primary key, auto increment             |
| student_id        | INT           | Foreign key -> `students.id`, ON DELETE CASCADE |
| subject           | VARCHAR(100)  |                                         |
| total_classes     | INT           |                                         |
| attended_classes  | INT           |                                         |

Unique together: (`student_id`, `subject`)

## Relationships

    users (1) ---- (1) students (1) ---- (many) marks
                                    \--- (many) attendance

Deleting a student also deletes their login account, marks and attendance.

## Rules used by the project
* Result: **Pass** if marks percentage is 40 or more, otherwise **Fail**.
* Attendance status: **Good** if 75% or more, otherwise **Low**.
* Percentages are calculated by the backend, not stored in the database.
