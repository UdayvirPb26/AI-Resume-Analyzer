# AI Resume Analyzer

AI Resume Analyzer is a Flask-based web application that analyzes resume content, detects technical skills, checks ATS readiness, compares the resume with a job description, and provides improvement suggestions.

## Features

- Paste resume text or upload PDF/TXT resume
- ATS readiness score
- Skill extraction
- Missing section detection
- Job description keyword matching
- Strengths and improvement suggestions
- Download analysis report as JSON
- Clean responsive frontend

## Tech Stack

- Python
- Flask
- HTML
- CSS
- JavaScript
- REST API
- PyPDF2
- NLP-style keyword extraction and resume scoring

## Project Structure

```text
AI_Resume_Analyzer/
├── app.py
├── analyzer.py
├── requirements.txt
├── optional_requirements_ai.txt
├── templates/
│   └── index.html
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── script.js
├── uploads/
├── .gitignore
└── README.md
```

## How to Run

### 1. Open the folder in VS Code

```bash
cd AI_Resume_Analyzer
```

### 2. Create virtual environment

Mac/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

### 3. Install requirements

```bash
pip install -r requirements.txt
```

### 4. Run the Flask app

```bash
python app.py
```

### 5. Open in browser

```text
http://127.0.0.1:5000
```

## Resume Project Description

**AI Resume Analyzer | Python, Flask, HTML, CSS, JavaScript, REST APIs, NLP**

- Developed a resume analysis web application that evaluates resumes and provides ATS-friendly improvement suggestions.
- Implemented skill extraction, missing section detection, job keyword matching, and resume scoring.
- Built Flask REST API routes to process resume input, analyze technical keywords, and return structured feedback.
- Designed a responsive frontend using HTML, CSS, and JavaScript for uploading resumes and displaying analysis reports.

## Note

This project is made as a practical Generative AI / NLP-inspired resume project. The default version is lightweight and runs quickly without downloading large AI models.
