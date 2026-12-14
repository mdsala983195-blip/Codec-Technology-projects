# Automated Resume Parser

A web application built with Python, Flask, and PDFPlumber that extracts candidate details (Name, Email, Phone, Skills, Education) from PDF resumes and stores them in a searchable database.

## Features
- Extracts raw text from multi-page PDF resumes using `pdfplumber`.
- Identifies contact details, technical skills, and academic qualifications.
- Stores extracted candidate profiles in a relational database (`resumes.db`).
- Built-in keyword search bar to filter candidates by skills, name, or degree.

## Setup & Installation
1. Clone the repository:
   ```bash
   git clone https://github.com/<your-username>/automated-resume-parser.git
   cd automated-resume-parser
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python app.py
   ```
4. Open `http://127.0.0.1:5000` in your browser.
