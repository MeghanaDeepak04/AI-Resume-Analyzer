# AI Resume Analyzer

AI Resume Analyzer is a Django-based web application that analyzes resumes against job descriptions and provides an ATS match score, matched skills, missing skills, smart suggestions, analysis history, and downloadable PDF reports.

## Features

- User signup, login, and logout
- Resume PDF upload
- Job description comparison
- ATS score calculation
- Matched skills detection
- Missing skills detection
- Smart resume improvement suggestions
- Analysis history dashboard
- Downloadable PDF report
- Responsive Bootstrap UI
- SQLite database integration

## Technologies Used

- Python
- Django
- HTML
- CSS
- Bootstrap
- SQLite
- PyPDF2
- Scikit-learn
- ReportLab

## How to Run

```bash
python -m venv venv
venv\Scripts\activate
pip install django PyPDF2 scikit-learn reportlab
python manage.py makemigrations
python manage.py migrate
python manage.py runserver