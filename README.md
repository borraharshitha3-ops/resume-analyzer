# Resume Analyzer

A web app that compares a resume (PDF) with a job description and shows a match score, matching and missing skills, and a quick resume checklist.

## Features
- Upload a resume as a PDF and paste any job description
- Match score based on skills found in the job description
- Lists skills you have and skills you are missing
- Resume checklist: email, phone, sections, links, length
- Input validation and a 2 MB upload limit
- Resumes are processed in memory and never stored

## Tech stack
Python, Flask, pypdf, regular expressions, HTML/CSS (Jinja2)

## How the score works
1. Extract text from the PDF with pypdf
2. Find known skills in the job description using whole-word regex matching
3. Check which of those skills also appear in the resume
4. Score = matched skills / skills required x 100

## Run locally
1. `python -m venv venv`
2. `venv\Scripts\activate` (Windows)
3. `pip install -r requirements.txt`
4. `python app.py`
5. Open http://127.0.0.1:5000

## Future improvements
- Larger skill dictionary and synonyms
- TF-IDF or embedding based similarity
- Suggestions for rewriting bullet points

## Live demo
(https://resumecheck-app.onrender.com)