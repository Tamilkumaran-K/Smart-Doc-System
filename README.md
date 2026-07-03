# 🧠 Smart Doc System

<div align="center">

![Python](https://img.shields.io/badge/Python-3.8+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-2.x-000000?style=for-the-badge&logo=flask&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![spaCy](https://img.shields.io/badge/spaCy-NLP-09A3D5?style=for-the-badge)
![OCR](https://img.shields.io/badge/Tesseract-OCR-5C2D91?style=for-the-badge)

**An intelligent document processing system that automatically extracts structured information from PDFs, DOCX files, and images using NLP and OCR.**

</div>

---

## 📌 Overview

Smart Doc System is a web-based application that allows users to upload documents (PDF, DOCX, JPG, PNG) and automatically extracts key information such as:

- 👤 **Name**
- 📧 **Email Address**
- 📞 **Phone Number**
- 🏫 **College / Institution**

Extracted data is validated, scored with a confidence percentage, and saved to a local database — with full admin management capabilities.

---

## ✨ Features

| Feature | Description |
|---|---|
| 📄 Multi-format Upload | Supports PDF, DOCX, JPG, JPEG, PNG, TXT |
| 🔍 Auto-extraction | Extracts Name, Email, Phone, College automatically |
| 🤖 NLP Processing | Uses spaCy's `en_core_web_sm` model for entity recognition |
| 👁️ OCR Support | Tesseract OCR for scanned/image-based PDFs |
| 📊 Confidence Scoring | Each extracted field gets a confidence score (0–100%) |
| 💾 Database Storage | Stores extracted data in SQLite with duplicate detection |
| 🔄 Version Logging | Logs original vs. edited field values for audit trails |
| 🔐 Admin Panel | Secure login-based admin dashboard |
| 👑 Role-Based Access | Supports `admin` and `super_admin` roles |
| 📤 CSV Export | Super admin can export all users to CSV |
| ✏️ CRUD Operations | Admin can Add, Edit, Delete user records |
| 🛡️ Input Sanitization | All inputs are sanitized before saving |
| 📁 File Validation | Extension + MIME-type validation with 5MB size limit |

---

## 🏗️ Tech Stack

### Backend
- **[Flask](https://flask.palletsprojects.com/)** — Lightweight Python web framework for routing and server logic
- **[SQLite3](https://www.sqlite.org/)** — Embedded relational database (no server needed)
- **[spaCy](https://spacy.io/)** (`en_core_web_sm`) — NLP library used for Named Entity Recognition (NER) to detect PERSON and ORG entities
- **[pdfplumber](https://github.com/jsvine/pdfplumber)** — Text extraction from PDF files
- **[python-docx](https://python-docx.readthedocs.io/)** — Text extraction from DOCX files
- **[pytesseract](https://github.com/madmaze/pytesseract)** — Python wrapper for Tesseract OCR engine (for image/scanned PDF text extraction)
- **[Pillow (PIL)](https://pillow.readthedocs.io/)** — Image handling for OCR pre-processing
- **[Werkzeug](https://werkzeug.palletsprojects.com/)** — Secure filename handling and file utilities

### Frontend
- **HTML5 / CSS3** — Semantic markup and custom styling
- **Vanilla JavaScript** — Async file upload, auto-fill form, and dynamic UI updates
- **Jinja2 Templates** — Flask's built-in templating engine for server-side rendering

### Information Extraction Strategy

The system uses a **multi-strategy pipeline** for each field:

```
Document Upload
      │
      ▼
Text Extraction
  ├── PDF      → pdfplumber  →  OCR fallback (Tesseract)
  ├── DOCX     → python-docx
  └── Image    → Tesseract OCR
      │
      ▼
Field Extraction (per field: Name, Email, Phone, College)
  1. Label-based Regex    → "Name: John Doe"  (confidence: 95–98%)
  2. Pattern-based Regex  → Email/phone patterns (confidence: 90–95%)
  3. NLP Fallback         → spaCy NER (PERSON / ORG)  (confidence: 85%)
      │
      ▼
Validation & Confidence Scoring
      │
      ▼
Database Storage + Version Log
```

---

## 📁 Project Structure

```
Smart-Doc-System/
├── app.py                    # Main Flask application & all routes
├── text_extractor.py         # PDF / DOCX / Image text extraction
├── information_extractor.py  # NLP + Regex field extraction pipeline
├── database.py               # SQLite DB operations (CRUD, stats, export)
├── security.py               # File validation, input sanitization, password hashing
├── tesseract.py              # Tesseract path configuration
├── requirements.txt          # Python dependencies
├── static/
│   ├── css/
│   │   └── style.css         # Application styling
│   └── js/
│       └── autofill.js       # Frontend upload & auto-fill logic
├── templates/
│   ├── base.html             # Base layout template
│   ├── index.html            # Home / upload page
│   ├── login.html            # Admin login page
│   ├── admin.html            # Admin dashboard
│   ├── add_user.html         # Add new user form
│   └── edit_user.html        # Edit existing user form
└── .gitignore
```

---

## 🚀 Getting Started

### Prerequisites

- Python 3.8+
- [Tesseract OCR](https://github.com/UB-Mannheim/tesseract/wiki) installed on your system
  - Windows: Install from the above link; default path: `C:\Program Files\Tesseract-OCR\tesseract.exe`
- pip

### Installation

```bash
# 1. Clone the repository
git clone https://github.com/YOUR_USERNAME/Smart-Doc-System.git
cd Smart-Doc-System

# 2. Create and activate a virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Download spaCy language model
python -m spacy download en_core_web_sm

# 5. Run the application
python app.py
```

### Access the App

- **Main App:** [http://localhost:5000](http://localhost:5000)
- **Admin Panel:** [http://localhost:5000/admin](http://localhost:5000/admin)
- **Admin Login:** [http://localhost:5000/login](http://localhost:5000/login)

> ⚠️ **Note:** An admin user must be manually inserted into the `admin_users` table in the SQLite database on first run.

---

## 🔒 Security Features

- ✅ File extension + size validation (max 5MB)
- ✅ Secure filename sanitization via Werkzeug
- ✅ Password hashing before storage
- ✅ Input sanitization to prevent injection
- ✅ Session-based authentication for admin routes
- ✅ Role-based access control (`admin` / `super_admin`)

---

## 📦 Dependencies

```txt
Flask
pdfplumber
python-docx
pytesseract
Pillow
spacy
```

> After installing, run: `python -m spacy download en_core_web_sm`

---

## 🤝 Contributing

Pull requests are welcome! For major changes, please open an issue first to discuss what you would like to change.

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

<div align="center">
Made with ❤️ using Flask + spaCy + Tesseract OCR
</div>
