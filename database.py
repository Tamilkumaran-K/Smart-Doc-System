import sqlite3
from datetime import datetime
import csv
import io
import json
from security import hash_password

DATABASE = "smartdoc.db"




def get_connection():
    conn = sqlite3.connect("smartdoc.db", timeout=10)
    conn.row_factory = sqlite3.Row
    return conn




def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

        #  User Data Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            phone TEXT UNIQUE,
            college TEXT,
            name_confidence REAL,
            email_confidence REAL,
            phone_confidence REAL,
            college_confidence REAL,
            file_path TEXT,
            timestamp DATETIME
        )
    """)

    #  Version Control Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS version_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            extracted_data TEXT,
            edited_data TEXT,
            difference_log TEXT,
            timestamp DATETIME
        )
    """)

    #  Admin Authentication Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS admin_users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            role TEXT
        )
    """)
    cursor.execute("""
    INSERT OR IGNORE INTO admin_users (username, password, role)
    VALUES (?, ?, ?)
    """, ("superadmin", hash_password("1234"), "super_admin"))

    cursor.execute("""
    INSERT OR IGNORE INTO admin_users (username, password, role)
    VALUES (?, ?, ?)
    """, ("admin", hash_password("1234"), "admin"))

    cursor.execute("""
    INSERT OR IGNORE INTO admin_users (username, password, role)
    VALUES (?, ?, ?)
    """, ("viewer", hash_password("1234"), "viewer"))

    conn.commit()
    conn.close()




def save_to_database(data, file_path=None):
    conn = get_connection()
    cursor = conn.cursor()

    email = data["email"]["value"]
    phone = data["phone"]["value"]

    # Duplicate Email Check
    cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
    if cursor.fetchone():
        conn.close()
        return {"status": "duplicate", "message": "Email already exists"}

    # Duplicate Phone Check
    cursor.execute("SELECT id FROM users WHERE phone = ?", (phone,))
    if cursor.fetchone():
        conn.close()
        return {"status": "duplicate", "message": "Phone number already exists"}

    cursor.execute("""
        INSERT INTO users (
            name, email, phone, college,
            name_confidence, email_confidence,
            phone_confidence, college_confidence,
            file_path,
            timestamp
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        data["name"]["value"],
        data["email"]["value"],
        data["phone"]["value"],
        data["college"]["value"],
        data["name"]["confidence"],
        data["email"]["confidence"],
        data["phone"]["confidence"],
        data["college"]["confidence"],
        file_path,
        datetime.now()
    ))

    conn.commit()
    conn.close()

    return {"status": "success", "message": "User saved successfully"}


def log_version(extracted_data, edited_data):
    conn = get_connection()
    cursor = conn.cursor()

    differences = {}

    for field in ["name", "email", "phone", "college"]:
        if extracted_data[field]["value"] != edited_data[field]["value"]:
            differences[field] = {
                "original": extracted_data[field]["value"],
                "edited": edited_data[field]["value"]
            }

    cursor.execute("""
        INSERT INTO version_logs (
            extracted_data,
            edited_data,
            difference_log,
            timestamp
        )
        VALUES (?, ?, ?, ?)
    """, (
        json.dumps(extracted_data),
        json.dumps(edited_data),
        json.dumps(differences),
        datetime.now()
    ))

    conn.commit()
    conn.close()




def get_all_users(search_email=None):
    conn = get_connection()
    cursor = conn.cursor()

    if search_email:
        cursor.execute(
            "SELECT * FROM users WHERE email LIKE ?",
            ('%' + search_email + '%',)
        )
    else:
        cursor.execute("SELECT * FROM users")

    rows = cursor.fetchall()
    conn.close()
    return rows


def export_users_to_csv():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users")
    rows = cursor.fetchall()
    conn.close()

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "ID", "Name", "Email", "Phone", "College",
        "Name Confidence", "Email Confidence",
        "Phone Confidence", "College Confidence",
        "Timestamp"
    ])

    writer.writerows(rows)

    output.seek(0)
    return output
def get_statistics():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT date(timestamp)) FROM users")
    active_days = cursor.fetchone()[0]

    conn.close()

    return {
        "total_users": total_users,
        "active_days": active_days
    }