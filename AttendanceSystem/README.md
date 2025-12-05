# Raspberry Pi 5 Face Recognition Attendance System

## Overview

This project implements a complete face recognition-based attendance system using **Raspberry Pi 5**, a **camera**, a **16×2 I2C LCD**, and a **buzzer**. The system captures student and teacher faces, extracts features, recognizes users in real-time, logs attendance in a **MySQL database**, and provides a **web interface** for live monitoring and CSV export.

---

## Features

- Real-time **face recognition** using Dlib’s 128D face descriptors.
- Attendance logging in **MySQL**, with support for **students and teachers**.
- **User ID-based tracking** to avoid ambiguity.
- **16×2 LCD display** showing user ID, name, and attendance status.
- **Buzzer alert** for successful attendance capture.
- Web interface with **auto-refresh** and **CSV export**.
- GUI for capturing new user faces using **Tkinter**.

---

## Folder Structure

AttendanceSystem/
│
├── data/
│ ├── data_faces_from_camera/ # Cropped face images
│ ├── features_all.csv # Extracted 128D features
│ └── dlib/ # Dlib model files
│
├── templates/
│ └── index.html # Web interface
│
├── static/
│ └── style.css # Web CSS
│
├── database/
│ └── attendance_schema.sql # MySQL database schema
│
├── face_recognition/
│ └── attendance_taker.py # Real-time recognition + hardware + DB
│
├── web_app/
│ └── app.py # Flask app
│
├── lcd_buzzer/
│ └── lcd_buzzer.py # LCD + buzzer integration
│
├── utils/
│ ├── features_extraction_to_csv.py # Extract 128D features and save CSV
│ └── get_faces_from_camera_tkinter.py # Tkinter GUI for capturing faces
│
├── helpers.py # Helper functions (DB, utils)
├── requirements.txt # Python dependencies
└── README.md

---

## Setup Guide

### 1. Raspberry Pi Setup

- Install **Raspberry Pi OS** (64-bit recommended) and enable SSH.
- Connect **Raspberry Pi Camera Module** and enable it via `raspi-config`.
- Connect **16×2 I2C LCD** and **buzzer** to GPIO/I2C pins.

### 2. Install Dependencies

sudo apt update
sudo apt install python3-pip libatlas-base-dev libopenblas-dev liblapack-dev
pip3 install -r requirements.txt

### 3. MySQL Database

Install MySQL Server:

sudo apt install mysql-server

Create database and tables using:

mysql -u root -p < database/attendance_schema.sql

### 4. Dlib Models

Place shape_predictor_68_face_landmarks.dat and dlib_face_recognition_resnet_model_v1.dat inside data/dlib/.

### 5. Capture Faces

python3 utils/get_faces_from_camera_tkinter.py

Input user_id and name, capture at least 5 images per person.

### 6. Extract Features

python3 utils/features_extraction_to_csv.py

Generates features_all.csv with user_id + 128D descriptors.

### 7. Start Attendance Recognition

python3 face_recognition/attendance_taker.py

Real-time recognition displays name + user ID + attendance on LCD, and triggers buzzer.

### 8. Launch Web Interface

python3 web_app/app.py

Open browser: http:// Pi-IP:5000/

Live attendance table with auto-refresh and CSV export button.

Hardware Connections
Component Pi Pin / Interface
Camera Module CSI Port
16×2 I2C LCD SDA / SCL (GPIO 2/3)
Buzzer GPIO Pin 17
Notes

Each user must have a unique ID to avoid conflicts in attendance tracking.

Ensure consistent lighting conditions for best face recognition accuracy.

Features CSV and MySQL database must be synchronized with captured faces.

License

MIT License

Authors

Developed by: Your Name

Contact:
