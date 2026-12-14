import os
import re
import sqlite3
import pdfplumber
from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config["UPLOAD_FOLDER"] = "uploads"
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)
DB_NAME = "resumes.db"

SKILLS_DB = [
    "python", "c", "c++", "java", "javascript", "html", "css", "react",
    "flask", "django", "sql", "postgresql", "sqlite", "git", "github",
    "machine learning", "nlp", "data structures", "linux", "docker"
]

EDUCATION_KEYWORDS = [
    "b.tech", "b.e", "bachelor", "m.tech", "master", "b.sc", "m.sc",
    "bca", "mca", "phd", "diploma", "computer science", "engineering"
]

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT,
            phone TEXT,
            skills TEXT,
            education TEXT,
            filename TEXT
        )
    """)
    conn.commit()
    conn.close()

def extract_text_from_pdf(filepath):
    text = ""
    with pdfplumber.open(filepath) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text

def parse_resume_text(text):
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    
    # Extract Name (usually the first non-empty header line)
    name = lines[0] if lines else "Unknown Candidate"

    # Extract Email & Phone
    email_match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
    email = email_match.group(0) if email_match else "Not found"

    phone_match = re.search(r"(\+?\d{1,3}[\s-]?)?\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}", text)
    phone = phone_match.group(0) if phone_match else "Not found"

    # Extract Skills
    text_lower = text.lower()
    found_skills = [skill.upper() if len(skill) <= 3 else skill.title()
                    for skill in SKILLS_DB if re.search(r"\b" + re.escape(skill) + r"\b", text_lower)]

    # Extract Education lines
    found_edu = []
    for line in lines:
        if any(edu in line.lower() for edu in EDUCATION_KEYWORDS):
            found_edu.append(line)

    return {
        "name": name[:60],
        "email": email,
        "phone": phone,
        "skills": ", ".join(sorted(set(found_skills))) or "None detected",
        "education": " | ".join(found_edu[:2]) or "Not detected"
    }

@app.route("/", methods=["GET", "POST"])
def index():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    if request.method == "POST":
        file = request.files.get("resume")
        if file and file.filename.endswith(".pdf"):
            filename = secure_filename(file.filename)
            filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
            file.save(filepath)

            raw_text = extract_text_from_pdf(filepath)
            parsed = parse_resume_text(raw_text)

            cursor.execute(
                "INSERT INTO candidates (name, email, phone, skills, education, filename) VALUES (?, ?, ?, ?, ?, ?)",
                (parsed["name"], parsed["email"], parsed["phone"], parsed["skills"], parsed["education"], filename)
            )
            conn.commit()
            conn.close()
            return redirect(url_for("index"))

    search_query = request.args.get("q", "").strip()
    if search_query:
        cursor.execute(
            "SELECT * FROM candidates WHERE name LIKE ? OR skills LIKE ? OR education LIKE ? ORDER BY id DESC",
            (f"%{search_query}%", f"%{search_query}%", f"%{search_query}%")
        )
    else:
        cursor.execute("SELECT * FROM candidates ORDER BY id DESC")

    candidates = cursor.fetchall()
    conn.close()
    return render_template("index.html", candidates=candidates, search_query=search_query)

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
