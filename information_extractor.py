import re
import spacy

nlp = spacy.load("en_core_web_sm")



# TEXT CLEANING


def clean_text(text):

    text = re.sub(r'\r', '\n', text)
    text = re.sub(r'\n+', '\n', text)
    return text.strip()


# VALIDATION HELPERS


def validate_email(email):
    return re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email)


def normalize_phone(phone):
    digits = re.sub(r'\D', '', phone)

    if digits.startswith("91") and len(digits) == 12:
        digits = digits[2:]

    return digits


def validate_phone(phone):
    return len(phone) == 10 and phone[0] in "6789"



# EMAIL EXTRACTION


def extract_email(text):
    text = clean_text(text)

    #  Label-based
    label_match = re.search(r'Email\s*:\s*([^\s]+)', text, re.IGNORECASE)
    if label_match:
        email = label_match.group(1)
        if validate_email(email):
            return {"value": email, "confidence": 98}

    #  Regex-based
    email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
    matches = list(set(re.findall(email_pattern, text)))  # duplicate removal

    for email in matches:
        if validate_email(email):
            return {"value": email, "confidence": 95}

    return {"value": "", "confidence": 0}



# PHONE EXTRACTION


def extract_phone(text):
    text = clean_text(text)

    #  Label-based
    label_match = re.search(r'Phone\s*:\s*([\+0-9\s-]+)', text, re.IGNORECASE)
    if label_match:
        phone = normalize_phone(label_match.group(1))
        if validate_phone(phone):
            return {"value": phone, "confidence": 97}

    #  Regex-based
    phone_pattern = r'(?:\+91[\-\s]?)?[6-9]\d{9}'
    matches = list(set(re.findall(phone_pattern, text)))

    for phone in matches:
        phone = normalize_phone(phone)
        if validate_phone(phone):
            return {"value": phone, "confidence": 92}

    return {"value": "", "confidence": 0}



# NAME EXTRACTION

def extract_name(text):
    text = clean_text(text)

   
    # 1️⃣ Label-based extraction
    
    label_match = re.search(
        r'Name\s*:\s*([A-Za-z.\s]+?)(?=\s*(Email|Phone|College|$))',
        text,
        re.IGNORECASE
    )

    if label_match:
        name = label_match.group(1).strip()
        validated = validate_name_structure(name)
        if validated:
            return {"value": validated, "confidence": 98}

    
    # 2️⃣ Header-based 
  
    lines = [line.strip() for line in text.split("\n") if line.strip()]

    if lines:
        first_line = lines[0]

        
        if "@" not in first_line and not re.search(r'\d{5,}', first_line):
            validated = validate_name_structure(first_line)
            if validated:
                return {"value": validated, "confidence": 90}

    
    #  NLP fallback
  
    doc = nlp(text)
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            validated = validate_name_structure(ent.text.strip())
            if validated:
                return {"value": validated, "confidence": 85}

    return {"value": "", "confidence": 0}

def validate_name_structure(name):


    name = name.strip()

    if any(char.isdigit() for char in name):
        return None

    parts = name.split()

   
    if len(parts) > 3:
        parts = parts[:3]

    cleaned_parts = []

    for part in parts:
        
        if len(part) == 1 and part.isalpha():
            cleaned_parts.append(part)
            break

       
        if len(part) == 2 and part[1] == '.' and part[0].isalpha():
            cleaned_parts.append(part)
            continue

       
        if part[0].isupper():
            cleaned_parts.append(part)
        else:
            break

    if 1 <= len(cleaned_parts) <= 3:
        return " ".join(cleaned_parts)

    return None


# COLLEGE EXTRACTION


def extract_college(text):
    text = clean_text(text)

    college_keywords = [
        "university",
        "college",
        "institute",
        "academy",
        "school",
        "polytechnic",
        "technology"
    ]

    lines = [line.strip() for line in text.split("\n") if line.strip()]

    
    #  Label-based

    label_match = re.search(
        r'College\s*:\s*(.+)',
        text,
        re.IGNORECASE
    )

    if label_match:
        validated = validate_college_structure(label_match.group(1), college_keywords)
        if validated:
            return {"value": validated, "confidence": 98}

    
    #  Line-based detection
    
    for line in lines:
        if any(keyword in line.lower() for keyword in college_keywords):
            validated = validate_college_structure(line, college_keywords)
            if validated:
                return {"value": validated, "confidence": 90}


    #  NLP fallback

    doc = nlp(text)
    for ent in doc.ents:
        if ent.label_ == "ORG":
            validated = validate_college_structure(ent.text.strip(), college_keywords)
            if validated:
                return {"value": validated, "confidence": 85}

    return {"value": "", "confidence": 0}


def validate_college_structure(text, keywords):
  
  

    text = text.strip()

    if any(char.isdigit() for char in text):
        
        return None

    lower_text = text.lower()

    
    if not any(keyword in lower_text for keyword in keywords):
        return None

    words = text.split()
    cleaned_parts = []

    for word in words:
        lower_word = word.lower()

        
        if len(word) == 2 and word[1] == '.' and word[0].isalpha():
            cleaned_parts.append(word)
            continue

        
        if word[0].isupper():
            cleaned_parts.append(word)
        else:
            break

        
        if any(keyword in lower_word for keyword in keywords):
            break

    result = " ".join(cleaned_parts)

    if len(result.split()) >= 2:
        return result

    return None




def extract_fields(text):
    text = clean_text(text)

    result = {
        "name": extract_name(text),
        "email": extract_email(text),
        "phone": extract_phone(text),
        "college": extract_college(text)
    }

    return result