# helpers.py
# Utility functions for Attendance System

import os
import csv
import logging
from datetime import datetime

# ----------------------
# File and folder helpers
# ----------------------
def ensure_dir(path):
    """Ensure a directory exists; create if it doesn't."""
    if not os.path.exists(path):
        os.makedirs(path)
        logging.info("Created directory: %s", path)


def list_folders(path):
    """Return a list of folders in a given directory."""
    if os.path.exists(path):
        return [f for f in os.listdir(path) if os.path.isdir(os.path.join(path, f))]
    return []


# ----------------------
# CSV helpers
# ----------------------
def write_csv(file_path, data, headers=None):
    """Write data to CSV. If headers provided, write header first."""
    ensure_dir(os.path.dirname(file_path))
    write_header = headers is not None and not os.path.exists(file_path)
    with open(file_path, mode='a', newline='') as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(headers)
        for row in data:
            writer.writerow(row)
    logging.info("CSV written/appended: %s", file_path)


def read_csv(file_path):
    """Read CSV into a list of rows."""
    if not os.path.exists(file_path):
        return []
    with open(file_path, mode='r') as f:
        reader = csv.reader(f)
        return list(reader)


# ----------------------
# Logging and timestamps
# ----------------------
def log_info(msg):
    """Standard logging info."""
    logging.info(msg)


def log_error(msg):
    """Standard logging error."""
    logging.error(msg)


def current_timestamp():
    """Return current timestamp string (YYYY-MM-DD HH:MM:SS)."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


# ----------------------
# Attendance helpers
# ----------------------
def generate_attendance_row(user_id, user_name, role="student"):
    """Create an attendance row for storing in DB or CSV."""
    return [user_id, user_name, role, current_timestamp()]
