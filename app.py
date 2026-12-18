import re
from flask import Flask, render_template, request
from pypdf import PdfReader

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # 2 MB limit

# Skill name -> words that count as that skill
SKILLS = {
    "Python": ["python"],
    "Java": ["java"],
    "JavaScript": ["javascript"],
    "TypeScript": ["typescript"],
    "C++": ["c++"],
    "C#": ["c#"],
    "SQL": ["sql"],
    "MySQL": ["mysql"],
    "PostgreSQL": ["postgresql", "postgres"],
    "MongoDB": ["mongodb", "mongo"],
    "SQLite": ["sqlite"],
    "HTML": ["html", "html5"],
    "CSS": ["css", "css3"],
    "React": ["react", "reactjs", "react.js"],
    "Angular": ["angular"],
    "Node.js": ["node.js", "nodejs", "node js"],
    "Flask": ["flask"],
    "Django": ["django"],
    "Bootstrap": ["bootstrap"],
    "REST API": ["rest api", "rest apis", "restful", "restful api", "restful apis"],
    "JSON": ["json"],
    "Git": ["git"],
    "GitHub": ["github"],
    "Docker": ["docker"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure"],
    "Google Cloud": ["gcp", "google cloud"],
    "Linux": ["linux"],
    "CI/CD": ["ci/cd", "cicd"],
    "Pandas": ["pandas"],
    "NumPy": ["numpy"],
    "Matplotlib": ["matplotlib"],
    "scikit-learn": ["scikit-learn", "sklearn", "scikit learn"],
    "TensorFlow": ["tensorflow"],
    "PyTorch": ["pytorch"],
    "Machine Learning": ["machine learning"],
    "Deep Learning": ["deep learning"],
    "Data Visualization": ["data visualization", "data visualisation"],
    "Excel": ["excel"],
    "Power BI": ["power bi", "powerbi"],
    "Tableau": ["tableau"],
    "Statistics": ["statistics", "statistical"],
    "Data Structures": ["data structures", "dsa"],
    "Algorithms": ["algorithms", "algorithm"],
    "OOP": ["oop", "oops", "object oriented", "object-oriented"],
    "Authentication": ["authentication", "authorization"],
    "Testing": ["unit testing", "pytest", "testing"],
    "Agile": ["agile", "scrum"],
    "Debugging": ["debugging"],
    "Problem Solving": ["problem solving", "problem-solving"],
    "Communication": ["communication"],
    "Teamwork": ["teamwork", "team work", "collaboration"],
    "Leadership": ["leadership"],
}


def extract_text(file):
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        text += (page.extract_text() or "") + "\n"
    return text.strip()


def find_skills(text):
    text = text.lower()
    found = set()
    for name, aliases in SKILLS.items():
        for alias in aliases:
            pattern = r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])"
            if re.search(pattern, text):
                found.add(name)
                break
    return found


def resume_checks(text):
    lower = text.lower()
    words = len(text.split())
    return [
        ("Email address", bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", text))),
        ("Phone number", bool(re.search(r"(\+\d{1,3}[\s-]?)?\d[\d\s-]{8,}\d", text))),
        ("Education section", "education" in lower),
        ("Skills section", "skills" in lower),
        ("Projects section", "project" in lower),
        ("Experience or internship", "experience" in lower or "internship" in lower),
        ("GitHub or LinkedIn link", "github" in lower or "linkedin" in lower),
        ("Good length (150 to 900 words)", 150 <= words <= 900),
    ]


def analyze(resume_text, job_desc):
    jd_skills = find_skills(job_desc)
    resume_skills = find_skills(resume_text)

    matched = sorted(jd_skills & resume_skills)
    missing = sorted(jd_skills - resume_skills)
    extra = sorted(resume_skills - jd_skills)

    score = round(len(matched) / len(jd_skills) * 100) if jd_skills else None

    if score is None:
        label, color = "", "#8a86a3"
    elif score >= 75:
        label, color = "Strong match", "#22a06b"
    elif score >= 50:
        label, color = "Decent match", "#f5a524"
    else:
        label, color = "Needs work", "#e5484d"

    return {
        "score": score,
        "label": label,
        "color": color,
        "matched": matched,
        "missing": missing,
        "extra": extra,
        "jd_count": len(jd_skills),
        "words": len(resume_text.split()),
        "checks": resume_checks(resume_text),
    }


@app.errorhandler(413)
def too_large(e):
    return render_template("index.html", error="File is too large (max 2 MB)."), 413


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "POST":
        file = request.files.get("resume")
        job_desc = request.form.get("job_desc", "").strip()

        if not file or file.filename == "":
            return render_template("index.html", error="Please upload your resume as a PDF.")
        if not file.filename.lower().endswith(".pdf"):
            return render_template("index.html", error="Only PDF files are supported.")
        if not job_desc:
            return render_template("index.html", error="Please paste the job description.")

        try:
            resume_text = extract_text(file)
        except Exception:
            return render_template("index.html", error="Could not read that PDF. Try another file.")

        if not resume_text:
            return render_template(
                "index.html", error="No text found. The PDF may be a scanned image."
            )

        return render_template(
            "index.html", job_desc=job_desc, result=analyze(resume_text, job_desc)
        )

    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)