# SkillMatch — Resume & Job Description Analyzer

SkillMatch is a Flask web application that compares a PDF resume with a job description. It highlights recognized skills, estimates keyword coverage and text similarity, and provides practical suggestions for tailoring an application.

> **Important:** The match score is a project heuristic, not an official ATS score, a measure of candidate ability, or a prediction of hiring outcomes. Only include skills you genuinely possess.

## Features

- Upload a PDF resume (maximum 5 MB) and paste a job description.
- Extract readable PDF text with **pypdf**.
- Detect technical skills using an alias dictionary and boundary-aware regular expressions.
- Compare wording with **TF-IDF and cosine similarity**.
- Show matched, missing, and additional recognized skills.
- Display a score breakdown and actionable suggestions.
- Print or save the report as PDF through the browser print dialog.
- Responsive dashboard with upload feedback and validation.
- Automated tests for skill detection, scoring, and edge cases.

## Tech stack

Python · Flask · pypdf · scikit-learn · HTML · CSS · JavaScript · unittest

## Score methodology

When recognized skills are present in the job description:

`Score = 75% × Skill Coverage + 25% × TF-IDF Similarity`

Skill coverage is the fraction of recognized job-description skills also detected in the resume. If no recognized skills are found in the job description, the app falls back to text similarity.

This heuristic does not parse every ATS format, assess the depth of a skill, or guarantee a hiring result.

## Run locally

Python 3.10+ is recommended.

```bash
git clone https://github.com/sharad2007-prog/resume-analyzer.git
cd resume-analyzer
python -m venv .venv
```

Activate the environment:

**Windows PowerShell**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install dependencies and start:

```bash
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Project structure

```text
resume-analyzer/
├── app.py
├── skills.py
├── requirements.txt
├── README.md
├── tests/
│   └── test_analyzer.py
├── templates/
│   └── index.html
└── static/
    ├── style.css
    └── script.js
```

## Current limitations

- Scanned/image-only PDFs are not OCR processed.
- Skill detection is dictionary-based; synonyms and context may be missed.
- A keyword mention does not prove proficiency.
- Similarity is sensitive to wording and PDF text extraction quality.
- The app processes uploads in memory. Review hosting logs and storage policies before handling real personal resumes.
- Flask's built-in server is for development; use a production WSGI server such as Gunicorn for deployment.

## Future improvements

- OCR support for scanned resumes.
- Section-aware parsing for education, projects, and experience.
- A broader skill taxonomy and contextual matching.
- Integration tests and continuous integration.
- Optional user-controlled history with explicit privacy controls.

## Live demo

[Open the deployed application](https://resume-analyzer-ci3b.onrender.com)

## Source code

[GitHub repository](https://github.com/sharad2007-prog/resume-analyzer)
