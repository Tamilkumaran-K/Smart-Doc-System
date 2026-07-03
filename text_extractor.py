import pdfplumber
from docx import Document
import pytesseract
from PIL import Image
import os
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"



def extract_text_from_pdf(file_path):
    extracted_text = ""

    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    extracted_text += text + "\n"

        # 🔥 Fallback to OCR if empty
        if not extracted_text.strip():
            return extract_text_from_image(file_path)

    except Exception as e:
        print(f"PDF Extraction Error: {e}")
        return ""

    return extracted_text



def extract_text_from_docx(file_path):
    
    extracted_text = ""

    try:
        doc = Document(file_path)
        for paragraph in doc.paragraphs:
            if paragraph.text:
                extracted_text += paragraph.text + "\n"

    except Exception as e:
        print(f"Error extracting DOCX text: {e}")
        return ""

    return extracted_text


def extract_text_from_image(file_path):
    
    try:
        image = Image.open(file_path)
        extracted_text = pytesseract.image_to_string(image)
        return extracted_text.strip()

    except Exception as e:
        print(f"Error extracting image text: {e}")
        return ""



def extract_text(file_path):
  

    if not file_path or not os.path.exists(file_path):
        print("Invalid file path.")
        return ""

    extension = file_path.rsplit(".", 1)[-1].lower()

    if extension == "pdf":
        return extract_text_from_pdf(file_path)

    elif extension == "docx":
        return extract_text_from_docx(file_path)

    elif extension in ["jpg", "jpeg", "png"]:
        return extract_text_from_image(file_path)

    else:
        print("Unsupported file type.")
        return ""