import re
import PyPDF2
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def clean_text(text):
    if not text:
        return ""

    text = text.encode("utf-8", errors="ignore").decode("utf-8")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def extract_text_from_pdf(pdf_file):
    text = ""

    try:
        reader = PyPDF2.PdfReader(pdf_file)

        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + " "

    except Exception:
        return ""

    return clean_text(text)


def get_skill_list():
    return [
        "python", "django", "flask", "html", "css", "javascript",
        "react", "sql", "mysql", "mongodb", "rest api", "git",
        "github", "machine learning", "ai", "nlp", "data analysis",
        "pandas", "numpy", "scikit-learn", "communication",
        "teamwork", "problem solving"
    ]


def find_missing_skills(resume_text, job_description):
    skills = get_skill_list()

    resume_lower = clean_text(resume_text).lower()
    job_lower = clean_text(job_description).lower()

    matched_skills = []
    missing_skills = []

    for skill in skills:
        if skill in job_lower:
            if skill in resume_lower:
                matched_skills.append(skill.title())
            else:
                missing_skills.append(skill.title())

    return matched_skills, missing_skills


def calculate_ats_score(resume_text, job_description):
    resume_text = clean_text(resume_text).lower()
    job_description = clean_text(job_description).lower()

    if not resume_text or not job_description:
        return 0

    matched_skills, missing_skills = find_missing_skills(resume_text, job_description)

    total_required_skills = len(matched_skills) + len(missing_skills)

    if total_required_skills > 0:
        skills_score = (len(matched_skills) / total_required_skills) * 60
    else:
        skills_score = 0

    try:
        documents = [resume_text, job_description]
        vectors = CountVectorizer().fit_transform(documents)
        similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
        similarity_score = similarity * 40
    except Exception:
        similarity_score = 0

    final_score = skills_score + similarity_score

    return round(final_score, 2)