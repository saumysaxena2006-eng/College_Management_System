-- =====================================================================
--  College Management System  -  MySQL setup script
--  Run this ONCE as the MySQL root user:
--      mysql -u root -p < database/schema.sql
--  (or open it in MySQL Workbench / phpMyAdmin and run it)
-- =====================================================================

-- 1) Database
CREATE DATABASE IF NOT EXISTS college_management_db
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

-- 2) A separate MySQL user for this project
CREATE USER IF NOT EXISTS 'college_user'@'localhost' IDENTIFIED BY 'College@123';
GRANT ALL PRIVILEGES ON college_management_db.* TO 'college_user'@'localhost';
FLUSH PRIVILEGES;

USE college_management_db;

-- 3) Tables ------------------------------------------------------------

-- Login accounts (1 admin + every student)
CREATE TABLE IF NOT EXISTS users (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    username       VARCHAR(50)  NOT NULL UNIQUE,
    password_hash  VARCHAR(255) NOT NULL,
    role           VARCHAR(10)  NOT NULL,              -- 'admin' or 'student'
    created_at     DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Student details
CREATE TABLE IF NOT EXISTS students (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    user_id     INT          NOT NULL UNIQUE,
    roll_no     VARCHAR(20)  NOT NULL UNIQUE,
    name        VARCHAR(100) NOT NULL,
    email       VARCHAR(100) NOT NULL UNIQUE,
    phone       VARCHAR(10)  NOT NULL,
    department  VARCHAR(20)  NOT NULL DEFAULT 'CSE',
    semester    INT          NOT NULL,
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Subject wise marks
CREATE TABLE IF NOT EXISTS marks (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    student_id      INT          NOT NULL,
    subject         VARCHAR(100) NOT NULL,
    semester        INT          NOT NULL,
    marks_obtained  FLOAT        NOT NULL,
    max_marks       INT          NOT NULL DEFAULT 100,
    UNIQUE KEY uq_marks_student_subject_sem (student_id, subject, semester),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
);

-- Subject wise attendance
CREATE TABLE IF NOT EXISTS attendance (
    id                INT AUTO_INCREMENT PRIMARY KEY,
    student_id        INT          NOT NULL,
    subject           VARCHAR(100) NOT NULL,
    total_classes     INT          NOT NULL,
    attended_classes  INT          NOT NULL,
    UNIQUE KEY uq_attendance_student_subject (student_id, subject),
    FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
);

-- Note: the default admin account (username: admin) is created automatically
-- by the FastAPI app the first time it starts, so no INSERT is needed here.
