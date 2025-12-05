-- ===========================================================
-- DATABASE: attendance_system
-- Tables: users, attendance_logs
-- Purpose: Face-recognition based attendance system
-- ===========================================================

-- Create the database (optional)
CREATE DATABASE IF NOT EXISTS attendance_system
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE attendance_system;

-- ===========================================================
-- USERS TABLE
-- Stores all registered users (students + teachers)
-- ===========================================================
CREATE TABLE IF NOT EXISTS users (
    user_id VARCHAR(20) PRIMARY KEY,       -- Student/Teacher ID (unique)
    name VARCHAR(100) NOT NULL,            -- Full name
    role ENUM('student', 'teacher') NOT NULL, -- User role
    class VARCHAR(20),                     -- Class/Grade (optional for teachers)
    image_folder VARCHAR(255),             -- Folder name inside data/data_faces_from_camera
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===========================================================
-- ATTENDANCE LOGS TABLE
-- Stores daily attendance records
-- ===========================================================
CREATE TABLE IF NOT EXISTS attendance_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id VARCHAR(20) NOT NULL,              -- Links to users.user_id
    date DATE NOT NULL,                        -- Attendance date
    time TIME NOT NULL,                        -- Attendance time
    verified_by VARCHAR(50) DEFAULT 'face',    -- How it was recorded
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_user
        FOREIGN KEY (user_id)
        REFERENCES users(user_id)
        ON DELETE CASCADE,

    -- Prevent duplicate attendance for same user on same date
    UNIQUE KEY unique_attendance (user_id, date)
);

-- ===========================================================
-- SAMPLE DEFAULT USERS (optional)
-- Remove or modify for production use
-- ===========================================================
INSERT INTO users (user_id, name, role, class, image_folder)
VALUES
('STU001', 'Sample Student', 'student', '10A', 'person_STU001'),
('TCH001', 'Sample Teacher', 'teacher', NULL, 'person_TCH001')
ON DUPLICATE KEY UPDATE name = name;
