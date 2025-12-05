"""
db_config.py
Centralized MySQL database connection module for the Attendance System.

All scripts (attendance_taker.py, web app, etc.) will import get_connection()
to safely interact with the MySQL server.

Adjust the credentials below as required for your Raspberry Pi setup.
"""

import mysql.connector
from mysql.connector import Error

# -------------------------------------------------------------
# Database Credentials — EDIT THESE BASED ON YOUR RPi SETUP
# -------------------------------------------------------------
DB_HOST = "localhost"          # MySQL server location
DB_USER = "root"               # MySQL username
DB_PASSWORD = "your_password"  # MySQL password
DB_NAME = "attendance_system"  # Database name


# -------------------------------------------------------------
# Get MySQL Connection (Auto-Reconnect + UTF-8 Support)
# -------------------------------------------------------------
def get_connection():
    """
    Returns a live MySQL database connection.
    Ensures UTF-8 encoding so names display correctly.
    """

    try:
        conn = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            charset="utf8mb4",
            collation="utf8mb4_unicode_ci",
            auth_plugin="mysql_native_password"  # Important for RPi
        )

        if conn.is_connected():
            return conn

    except Error as e:
        print(f"[DB ERROR] Could not connect to MySQL: {e}")
        return None


# -------------------------------------------------------------
# Simple Query Executors (Optional Helpers)
# -------------------------------------------------------------
def execute_query(query, params=None):
    """
    Execute INSERT/UPDATE/DELETE queries safely.
    Returns True if successful, False otherwise.
    """
    conn = get_connection()
    if conn is None:
        return False

    try:
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        return True

    except Error as e:
        print(f"[DB ERROR] Query Failed: {e}")
        return False

    finally:
        cursor.close()
        conn.close()


def fetch_all(query, params=None):
    """
    Fetches multiple rows from a SELECT query.
    Returns a list of tuples or empty list on error.
    """
    conn = get_connection()
    if conn is None:
        return []

    try:
        cursor = conn.cursor(dictionary=True)
        cursor.execute(query, params)
        return cursor.fetchall()

    except Error as e:
        print(f"[DB ERROR] Fetch Failed: {e}")
        return []

    finally:
        cursor.close()
        conn.close()
