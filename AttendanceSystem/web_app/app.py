# web_app/app.py
from flask import Flask, render_template, send_file
import mysql.connector
import csv
from io import StringIO
from datetime import datetime

app = Flask(__name__)

# ---------- Database Configuration ----------
DB_CONFIG = {
    'host': 'localhost',
    'user': 'your_mysql_username',
    'password': 'your_mysql_password',
    'database': 'attendance_system'
}

# ---------- Helper Function to Get Attendance ----------
def fetch_attendance():
    """Fetch all attendance records from the database."""
    conn = mysql.connector.connect(**DB_CONFIG)
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM attendance ORDER BY date DESC, time DESC")
    records = cursor.fetchall()
    cursor.close()
    conn.close()
    return records

# ---------- Route: Home Page ----------
@app.route('/')
def index():
    """
    Renders the live attendance page.
    Auto-refresh is handled in index.html with <meta refresh>.
    """
    attendance = fetch_attendance()
    return render_template('index.html', attendance=attendance)

# ---------- Route: Export CSV ----------
@app.route('/export_csv')
def export_csv():
    """
    Exports the attendance records as a CSV file.
    Generates CSV in-memory and returns it for download.
    """
    attendance = fetch_attendance()
    si = StringIO()
    cw = csv.writer(si)
    # Write header
    cw.writerow(['User ID', 'Name', 'Role', 'Date', 'Time', 'Status'])
    # Write data rows
    for rec in attendance:
        cw.writerow([rec['user_id'], rec['name'], rec['role'],
                     rec['date'], rec['time'], rec['status']])
    # Set up file for download
    output = si.getvalue()
    si.close()
    filename = f"attendance_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    return send_file(
        StringIO(output),
        mimetype='text/csv',
        as_attachment=True,
        attachment_filename=filename
    )

# ---------- Main ----------
if __name__ == '__main__':
    # Run Flask app on all interfaces so Raspberry Pi can be accessed on local network
    app.run(host='0.0.0.0', port=5000, debug=True)
