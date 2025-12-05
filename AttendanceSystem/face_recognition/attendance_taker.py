"""
attendance_taker.py
Raspberry Pi 5 Face Recognition Attendance System

Functions:
- Load saved features (CSV) containing user_id + embeddings
- Real-time face recognition using OpenCV + dlib
- Register attendance to MySQL (attendance_logs table)
- Display user_id + name on 16x2 I2C LCD
- Trigger buzzer after successful attendance
- Prevent double attendance per day

Make sure:
- MySQL database is created using attendance_schema.sql
- db_config.py is correctly configured
- dlib models and CSV features exist
"""

import cv2
import dlib
import numpy as np
import pandas as pd
import datetime
import time
import RPi.GPIO as GPIO

from imutils.face_utils import rect_to_bb
from db_config import execute_query, fetch_all

# ---------------------------------------------
# LCD Imports (from lcd_buzzer.py)
# ---------------------------------------------
from lcd_buzzer import init_lcd, lcd_write, beep

# Initialize LCD (only once)
lcd = init_lcd()

# ---------------------------------------------
# Buzzer GPIO Pin
# ---------------------------------------------
BUZZER_PIN = 18
GPIO.setmode(GPIO.BCM)
GPIO.setup(BUZZER_PIN, GPIO.OUT)


# ---------------------------------------------------------
# Load Dlib Models (must exist in /data/dlib/)
# ---------------------------------------------------------
predictor_path = "data/dlib/shape_predictor_68_face_landmarks.dat"
face_rec_model_path = "data/dlib/dlib_face_recognition_resnet_model_v1.dat"

detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor(predictor_path)
face_rec = dlib.face_recognition_model_v1(face_rec_model_path)


# ---------------------------------------------------------
# Load CSV: user_id, name, 128d face embedding
# ---------------------------------------------------------
def load_features():
    """
    Reads features_all.csv and returns:
    - user_ids list
    - names list
    - embeddings (N×128 array)
    """
    csv_path = "data/features_all.csv"
    df = pd.read_csv(csv_path)

    user_ids = df["user_id"].tolist()
    names = df["name"].tolist()

    embeddings = df.iloc[:, 2:].values  # Skip user_id, name

    return user_ids, names, embeddings


USER_IDS, NAMES, EMBEDDINGS = load_features()


# ---------------------------------------------------------
# Compute face descriptor (128D vector)
# ---------------------------------------------------------
def get_face_embedding(face_img, face_rect):
    shape = predictor(face_img, face_rect)
    face_descriptor = face_rec.compute_face_descriptor(face_img, shape)
    return np.array(face_descriptor, dtype=np.float64)


# ---------------------------------------------------------
# Find best match from known embeddings
# ---------------------------------------------------------
def recognize_face(embedding):
    """
    Returns user_id, name if matched; else (None, None)
    """
    distances = np.linalg.norm(EMBEDDINGS - embedding, axis=1)
    idx = np.argmin(distances)
    min_dist = distances[idx]

    threshold = 0.45  # Recommended for dlib

    if min_dist < threshold:
        return USER_IDS[idx], NAMES[idx]
    else:
        return None, None


# ---------------------------------------------------------
# Prevent multiple attendance in a day
# ---------------------------------------------------------
def already_marked_today(user_id):
    today = datetime.date.today().isoformat()

    rows = fetch_all(
        "SELECT id FROM attendance_logs WHERE user_id = %s AND date = %s",
        (user_id, today)
    )

    return len(rows) > 0


# ---------------------------------------------------------
# Insert attendance record
# ---------------------------------------------------------
def insert_attendance(user_id):
    today = datetime.date.today().isoformat()
    now = datetime.datetime.now().strftime("%H:%M:%S")

    query = """
        INSERT INTO attendance_logs (user_id, date, time)
        VALUES (%s, %s, %s)
    """
    execute_query(query, (user_id, today, now))


# ---------------------------------------------------------
# LCD + Buzzer Actions
# ---------------------------------------------------------
def notify_hardware(user_id, name, status="MARKED"):
    """
    LCD line 1 → User ID
    LCD line 2 → Name or status
    """
    lcd_write(f"ID:{user_id}")
    lcd_write(f"{name}-{status}", line=2)
    beep()


# ---------------------------------------------------------
# Main Loop
# ---------------------------------------------------------
def start_recognition():
    """
    Opens camera and begins real-time recognition.
    """

    cam = cv2.VideoCapture(0)  # /dev/video0
    print("Face Recognition Started…")

    while True:
        ret, frame = cam.read()
        if not ret:
            continue

        # Convert to RGB for dlib
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

        faces = detector(rgb, 0)

        for face in faces:
            # Draw rectangle
            (x, y, w, h) = rect_to_bb(face)
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

            # 128D vector
            embedding = get_face_embedding(rgb, face)

            # Match
            user_id, name = recognize_face(embedding)

            if user_id is not None:
                # Display name on frame
                cv2.putText(frame, f"{name} ({user_id})",
                            (x, y - 10),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.7, (0, 255, 0), 2)

                # Check if already marked
                if already_marked_today(user_id):
                    notify_hardware(user_id, name, status="EXIST")
                else:
                    insert_attendance(user_id)
                    notify_hardware(user_id, name, status="OK")

            else:
                cv2.putText(frame, "Unknown",
                            (x, y - 10),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.7, (0, 0, 255), 2)

        # Show video
        cv2.imshow("Attendance System", frame)

        key = cv2.waitKey(1)
        if key == 27:  # Press ESC to exit
            break

    cam.release()
    cv2.destroyAllWindows()
    GPIO.cleanup()


# ---------------------------------------------------------
# Start system
# ---------------------------------------------------------
if __name__ == "__main__":
    start_recognition()
