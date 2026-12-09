import re
from io import BytesIO

from flask import Flask, jsonify, render_template, request
from pypdf import PdfReader
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS, TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from skills import SKILLS

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024  # 5 MB

EXTRA_STOP_WORDS = {
    "experience", "work", "working", "team", "teams", "ability", "strong",
    "good", "years", "year", "required", "preferred", "role", "job",
    "skills", "skill", "knowledge", "understanding", "responsibilities",
    "looking", "candidate", "company", "including", "using", "use", "will",
}
STOP_WORDS = set(ENGLISH_STOP_WORDS) | EXTRA_STOP_WORDS


def build_patterns():
    """Compile aliases with boundaries so Java does not match JavaScript."""
    patterns = {}
    for skill, aliases in SKILLS.items():
        alternatives = "|".join(
            re.escape(alias) for alias in sorted(aliases, key=len, reverse=True)
        )
        patterns[skill] = re.compile(
            rf"(?<![a-z0-9+#])(?:{alternatives})(?![a-z0-9+#])",
            re.IGNORECASE,
        )
    return patterns


SKILL_PATTERNS = build_patterns()


def clean(text):
    """Normalize text while retaining symbols used in technical skills."""
    text = (text or "").lower()
    text = re.sub(r"[^a-z0-9+#./\-\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def find_skills(text):
    normalized = clean(text)
    return {name for name, pattern in SKILL_PATTERNS.items() if pattern.search(normalized)}


def extract_pdf_text(file_storage):
    """Validate the PDF signature and extract text from all pages."""
    raw = file_storage.read()
    file_storage.stream.seek(0)
    if not raw.startswith(b"%PDF-"):
        raise ValueError("The uploaded file is not a valid PDF.")
    reader = PdfReader(BytesIO(raw), strict=False)
    if reader.is_encrypted:
        raise ValueError("Password-protected PDFs are not supported.")
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def calculate_similarity(resume_text, job_text):
    """Return TF-IDF cosine similarity; safely handle empty vocabularies."""
    if not resume_text.strip() or not job_text.strip():
        return 0.0
    try:
        vectorizer = TfidfVectorizer(
            stop_words=list(STOP_WORDS),
            ngram_range=(1, 2),
            sublinear_tf=True,
        )
        matrix = vectorizer.fit_transform([resume_text, job_text])
        return float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])
    except ValueError:
        # For example, both texts may contain only stop words.
        return 0.0


def analyze(resume_text, jd_text):
    resume_clean = clean(resume_text)
    jd_clean = clean(jd_text)
    similarity = calculate_similarity(resume_clean, jd_clean)

    job_skills = find_skills(jd_text)
    resume_skills = find_skills(resume_text)
    matched = sorted(job_skills & resume_skills)
    missing = sorted(job_skills - resume_skills)
    extra = sorted(resume_skills - job_skills)

    coverage = len(matched) / len(job_skills) if job_skills else 0.0
    # This is a transparent heuristic, not a real ATS ranking or hiring prediction.
    if job_skills:
        score = round((0.75 * coverage + 0.25 * similarity) * 100)
    else:
        score = round(similarity * 100)

    tips = []
    if not job_skills:
        tips.append(
            "No recognized skills were detected in the job description. "
            "Include its technical requirements for a more useful comparison."
        )
    if missing:
        tips.append(
            "Review the missing skills and add them only where your actual "
            "experience, projects, or coursework supports them."
        )
    if len(resume_text.split()) < 150:
        tips.append(
            "Your resume has relatively little readable text. Consider adding "
            "specific project details, tools, and measurable outcomes."
        )
    if not re.search(r"\d", resume_text):
        tips.append(
            "Where accurate, quantify project impact with metrics such as "
            "load time, records processed, or users supported."
        )
    if not re.search(r"github\.com|linkedin\.com", resume_text, re.IGNORECASE):
        tips.append("Consider including your GitHub and LinkedIn profile links.")
    if score < 50 and job_skills:
        tips.append(
            "Tailor your project and experience descriptions to the role, "
            "without adding skills you do not have."
        )
    if not tips:
        tips.append(
            "Good overlap detected. Review the suggestions and proofread your "
            "resume before applying."
        )

    return {
        "score": score,
        "similarity": round(similarity * 100),
        "coverage": round(coverage * 100),
        "matched": matched,
        "missing": missing,
        "extra": extra,
        "job_skill_count": len(job_skills),
        "tips": tips,
        "score_note": (
            "This score is an estimate based on detected skills and text similarity. "
            "It is not an official ATS score or a prediction of interview selection."
        ),
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze_route():
    job_text = request.form.get("job_description", "").strip()
    uploaded_file = request.files.get("resume")

    if not uploaded_file or not uploaded_file.filename:
        return jsonify({"error": "Please upload your resume as a PDF."}), 400
    if not uploaded_file.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Only PDF files are supported."}), 400
    if len(job_text) < 30:
        return jsonify({"error": "Please paste a job description with at least 30 characters."}), 400

    try:
        resume_text = extract_pdf_text(uploaded_file)
    except Exception:
        app.logger.exception("Resume PDF could not be processed")
        return jsonify({
            "error": "We couldn't read this PDF. Check that it is a valid, unlocked PDF and try again."
        }), 400

    if len(resume_text.strip()) < 50:
        return jsonify({
            "error": "No readable text was found. Scanned/image-only PDFs are not supported yet."
        }), 400

    return jsonify(analyze(resume_text, job_text))


@app.errorhandler(413)
def file_too_large(_error):
    return jsonify({"error": "File is too large. Please upload a PDF smaller than 5 MB."}), 413


if __name__ == "__main__":
    app.run(debug=False)
