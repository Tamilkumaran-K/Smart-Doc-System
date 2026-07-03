import os
import re
import hashlib
from werkzeug.utils import secure_filename


# File Upload Security

ALLOWED_EXTENSIONS = {"pdf", "docx", "jpg", "jpeg", "png"}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB


def validate_file(file):
    """
    Validates:
    - File exists
    - Allowed extension
    - Size limit
    """

    if not file or file.filename == "":
        return False, "No file selected"

    filename = secure_filename(file.filename)

    if "." not in filename:
        return False, "Invalid file format"

    extension = filename.rsplit(".", 1)[1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        return False, "Unsupported file type"

    file.seek(0, os.SEEK_END)
    size = file.tell()
    file.seek(0)

    if size > MAX_FILE_SIZE:
        return False, "File exceeds 5MB limit"

    return True, filename



# Input Sanitization

def sanitize_input(text):
  

    if not text:
        return ""

    text = re.sub(r"<.*?>", "", text)  # Remove HTML tags
    text = text.strip()

    return text



# Password Hashing


def hash_password(password):
 
    if not password:
        return ""

    return hashlib.sha256(password.encode()).hexdigest()