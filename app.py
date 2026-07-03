from flask import Flask, render_template, request, jsonify
from werkzeug.utils import secure_filename
from pathlib import Path
from analyzer import analyze_resume, extract_text_from_pdf

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = {"pdf", "txt"}


def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    resume_text = request.form.get("resume_text", "").strip()
    job_role = request.form.get("job_role", "").strip()
    job_description = request.form.get("job_description", "").strip()

    uploaded_file = request.files.get("resume_file")

    if uploaded_file and uploaded_file.filename:
        if not allowed_file(uploaded_file.filename):
            return jsonify({"error": "Only PDF and TXT files are supported."}), 400

        filename = secure_filename(uploaded_file.filename)
        file_path = UPLOAD_DIR / filename
        uploaded_file.save(file_path)

        if filename.lower().endswith(".pdf"):
            resume_text = extract_text_from_pdf(file_path)
        else:
            resume_text = file_path.read_text(encoding="utf-8", errors="ignore")

    if not resume_text:
        return jsonify({"error": "Please paste resume text or upload a PDF/TXT resume."}), 400

    result = analyze_resume(
        resume_text=resume_text,
        job_role=job_role,
        job_description=job_description,
    )

    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True)
