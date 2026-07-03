import os
from flask import Flask, render_template, request, jsonify
import io
from werkzeug.utils import secure_filename

from text_extractor import extract_text
from information_extractor import extract_fields
app = Flask(__name__)
from database import create_tables
create_tables()
from database import save_to_database, log_version
from database import get_all_users, export_users_to_csv
from flask import send_file
from security import validate_file, sanitize_input, hash_password
from flask import session, redirect, url_for
from database import get_connection ,get_statistics
import sqlite3


app.secret_key = "super_secure_key"


UPLOAD_FOLDER = "uploads"
ALLOWED_EXTENSIONS = {"pdf", "docx", "jpg", "jpeg", "png","txt"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_FILE_SIZE

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def allowed_file(filename):
    return "." in filename and \
           filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")



@app.route("/upload", methods=["POST"])
def upload_file():
    file = request.files.get("file")


    is_valid, result = validate_file(file)

    if not is_valid:
        return jsonify({"error": result}), 400

    filename = result


    file_path = os.path.join(app.config["UPLOAD_FOLDER"], filename)

    try:
        file.save(file_path)
    except Exception:
        return jsonify({"error": "File saving failed"}), 500


    raw_text = extract_text(file_path)

 
    if not raw_text or not raw_text.strip():
        return jsonify({"error": "Text extraction failed"}), 400


    structured_data = extract_fields(raw_text)


    avg_confidence = (
        structured_data["name"]["confidence"] +
        structured_data["email"]["confidence"] +
        structured_data["phone"]["confidence"] +
        structured_data["college"]["confidence"]
    ) / 4

    structured_data["accuracy_score"] = round(avg_confidence, 2)

   
    session["extracted_data"] = structured_data
    session["file_path"] = file_path

    return jsonify(structured_data)





@app.route("/save", methods=["POST"])
def save_data():
    data = request.get_json()

    if not data:
        return jsonify({"error": "Invalid data"}), 400

    for field in ["name", "email", "phone", "college"]:
        if field in data and "value" in data[field]:
            data[field]["value"] = sanitize_input(data[field]["value"])


    extracted_data = session.get("extracted_data")

    result = save_to_database(data, session.get("file_path"))

    if result["status"] == "duplicate":
        return jsonify(result), 400


    if extracted_data:
        log_version(extracted_data, data)

    return jsonify(result)



@app.route("/admin")
def admin_dashboard():
    if "admin" not in session:
        return redirect("/login")

    if session.get("role") not in ["admin", "super_admin"]:
        return "Access Denied"

    search_email = request.args.get("search")
    users = get_all_users(search_email)
    stats = get_statistics()

    return render_template("admin.html", users=users, stats=stats)


@app.route("/export")
def export_csv():
    if session.get("role") != "super_admin":
        return "Access Denied"

    output = export_users_to_csv()
    ...

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = hash_password(request.form.get("password"))

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM admin_users WHERE username = ? AND password = ?",
            (username, password)
        )

        user = cursor.fetchone()
        conn.close()

        if user:
            session["admin"] = username
            session["role"] = user[3]  
            return redirect("/admin")
        else:
            return "Invalid credentials"

    return render_template("login.html")
@app.route("/stats")
def stats():
    stats = get_statistics()
    return jsonify(stats)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/delete/<int:user_id>", methods=["POST"])
def delete_user(user_id):
    if "admin" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()

    return redirect("/admin")

@app.route("/edit/<int:user_id>", methods=["GET", "POST"])
def edit_user(user_id):
    if "admin" not in session:
        return redirect("/login")

    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        college = request.form["college"]

        cursor.execute("""
            UPDATE users
            SET name=?, email=?, phone=?, college=?
            WHERE id=?
        """, (name, email, phone, college, user_id))

        conn.commit()
        conn.close()
        return redirect("/admin")

    cursor.execute("SELECT * FROM users WHERE id=?", (user_id,))
    user = cursor.fetchone()
    conn.close()

    return render_template("edit_user.html", user=user)


@app.route("/add", methods=["GET", "POST"])
def add_user():
    if "admin" not in session:
        return redirect("/login")

    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        college = request.form["college"]

        try:
            with get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO users (name, email, phone, college)
                    VALUES (?, ?, ?, ?)
                """, (name, email, phone, college))
                conn.commit()

        except sqlite3.IntegrityError:
            return "Phone number already exists!"

        except sqlite3.OperationalError as e:
            return f"Database error: {str(e)}"

        return redirect("/admin")

    return render_template("add_user.html")

if __name__ == "__main__":
    app.run(debug=True)

"""import os

if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_DEBUG") == "1")"""