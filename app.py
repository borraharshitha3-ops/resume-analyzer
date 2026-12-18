from flask import Flask, render_template, request
from pypdf import PdfReader

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 2 * 1024 * 1024  # 2 MB limit


def extract_text(file):
    reader = PdfReader(file)
    text = ""
    for page in reader.pages:
        text += (page.extract_text() or "") + "\n"
    return text.strip()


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
                "index.html",
                error="No text found. The PDF may be a scanned image.",
            )

        return render_template(
            "index.html",
            job_desc=job_desc,
            preview=resume_text[:900],
            word_count=len(resume_text.split()),
        )

    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)