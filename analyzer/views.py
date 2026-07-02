from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from reportlab.pdfgen import canvas

from .utils import extract_text_from_pdf, calculate_ats_score, find_missing_skills
from .models import ResumeAnalysis
from .forms import SignUpForm


def generate_suggestion(score, missing_skills):
    if score >= 75:
        base = "Excellent match! Your resume is suitable for this job role."
    elif score >= 50:
        base = "Good match. Your resume is relevant, but you can improve it further."
    else:
        base = "Your resume needs improvement for this job role."

    if missing_skills:
        skills_text = ", ".join(missing_skills[:5])
        return f"{base} Add or highlight these skills in your resume: {skills_text}. Also include projects that demonstrate these skills."

    return f"{base} Your listed skills match the job description well. Improve your resume by adding measurable project outcomes and GitHub links."


def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("home")
    else:
        form = SignUpForm()

    return render(request, "analyzer/signup.html", {"form": form})


@login_required
def home(request):
    if request.method == "POST":
        resume = request.FILES.get("resume")
        job_description = request.POST.get("job_description", "")

        if not resume:
            return render(request, "analyzer/home.html", {
                "error": "Please upload a resume PDF."
            })

        if not job_description.strip():
            return render(request, "analyzer/home.html", {
                "error": "Please paste the job description."
            })

        resume_text = extract_text_from_pdf(resume)

        if not resume_text.strip():
            return render(request, "analyzer/result.html", {
                "score": 0,
                "matched_skills": [],
                "missing_skills": [],
                "suggestion": "Could not read text from this PDF. Please upload a text-based PDF.",
                "analysis_id": None
            })

        score = calculate_ats_score(resume_text, job_description)
        matched_skills, missing_skills = find_missing_skills(resume_text, job_description)
        suggestion = generate_suggestion(score, missing_skills)

        analysis = ResumeAnalysis.objects.create(
            user=request.user,
            resume_file=resume,
            job_description=job_description,
            ats_score=score,
            matched_skills=", ".join(matched_skills),
            missing_skills=", ".join(missing_skills),
            suggestion=suggestion
        )

        return render(request, "analyzer/result.html", {
            "score": score,
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "suggestion": suggestion,
            "analysis_id": analysis.id
        })

    return render(request, "analyzer/home.html")


@login_required
def history(request):
    analyses = ResumeAnalysis.objects.filter(user=request.user).order_by("-created_at")

    total = analyses.count()

    if total > 0:
        average = round(sum(a.ats_score for a in analyses) / total, 2)
        highest = max(a.ats_score for a in analyses)
    else:
        average = 0
        highest = 0

    return render(request, "analyzer/history.html", {
        "analyses": analyses,
        "total": total,
        "average": average,
        "highest": highest
    })


@login_required
def download_report(request, analysis_id):
    analysis = ResumeAnalysis.objects.get(id=analysis_id, user=request.user)

    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="resume_analysis_report.pdf"'

    p = canvas.Canvas(response)

    p.setFont("Helvetica-Bold", 18)
    p.drawString(160, 800, "AI Resume Analyzer Report")

    p.setFont("Helvetica", 12)
    p.drawString(50, 750, f"ATS Score: {analysis.ats_score}%")
    p.drawString(50, 720, f"Suggestion: {analysis.suggestion[:90]}")

    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, 680, "Matched Skills:")
    p.setFont("Helvetica", 12)
    p.drawString(50, 655, analysis.matched_skills or "No matched skills found")

    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, 615, "Missing Skills:")
    p.setFont("Helvetica", 12)
    p.drawString(50, 590, analysis.missing_skills or "No missing skills found")

    p.setFont("Helvetica", 10)
    p.drawString(50, 540, f"Generated on: {analysis.created_at}")
    p.drawString(50, 520, "Developed by Meghana D")

    p.showPage()
    p.save()

    return response