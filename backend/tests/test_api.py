"""Comprehensive automated test suite for the AI Resume Analyzer backend."""
import io
import os
import tempfile
import pytest
from docx import Document
from reportlab.pdfgen import canvas

from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.models import Job, Skill, User


class TempTestConfig(TestConfig):
    UPLOAD_FOLDER = tempfile.mkdtemp(prefix="resume_test_uploads_")


@pytest.fixture
def app():
    test_app = create_app(TempTestConfig, seed=True)
    yield test_app
    with test_app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def _make_sample_pdf_bytes() -> bytes:
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    lines = [
        "Riya Verma",
        "riya.verma@example.com | +91 9876543210 | github.com/riyaverma",
        "SUMMARY",
        "Final-year B.Sc. Computer Science student skilled in Python, SQL, and Data Analytics.",
        "EDUCATION",
        "B.Sc. Computer Science, Mumbai University, 2023 - 2026, CGPA: 8.9",
        "TECHNICAL SKILLS",
        "Python, SQL, Excel, Pandas, NumPy, HTML, CSS, Git, Communication, Teamwork",
        "PROJECTS",
        "- Customer Churn Analysis Dashboard: Built predictive model in Python and Pandas achieving 86% accuracy across 5,000 records.",
        "- Student Portal Web App: Developed responsive frontend with HTML and CSS.",
        "EXPERIENCE",
        "- Data Analyst Intern at FinPulse (2025 - 2025): Analyzed sales data using SQL and Excel, improving reporting speed by 25%.",
        "CERTIFICATIONS",
        "- Google Data Analytics Certificate",
    ]
    y = 800
    for line in lines:
        c.drawString(40, y, line)
        y -= 20
    c.save()
    buf.seek(0)
    return buf.read()


def _make_sample_docx_bytes() -> bytes:
    doc = Document()
    doc.add_paragraph("Karan Mehta")
    doc.add_paragraph("karan.mehta@example.com | 9123456789")
    doc.add_paragraph("EDUCATION")
    doc.add_paragraph("Bachelor of Science in Information Technology, 2022 - 2025")
    doc.add_paragraph("SKILLS")
    table = doc.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "JavaScript, React, HTML, CSS"
    table.cell(0, 1).text = "Node.js, MongoDB, Git, Problem Solving"
    doc.add_paragraph("PROJECTS")
    doc.add_paragraph("- E-Commerce Storefront: Built full stack web app using React, Node.js, and MongoDB.")
    buf = io.BytesIO()
    doc.save(buf)
    buf.seek(0)
    return buf.read()


def _register_and_login(client, email="tester@example.com", password="Password123", name="Test Student"):
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": name,
            "email": email,
            "password": password,
            "target_role": "Data Analyst",
            "interests": ["Data Analyst", "Python Developer"],
        },
    )
    assert reg.status_code == 201
    token = reg.get_json()["token"]
    return {"Authorization": f"Bearer {token}"}


def test_registration_login_and_profile(client):
    headers = _register_and_login(client, email="alice@example.com", name="Alice Rao")

    # Duplicate email fails
    dup = client.post(
        "/api/auth/register",
        json={"full_name": "Alice Two", "email": "alice@example.com", "password": "Password123"},
    )
    assert dup.status_code == 409

    # Login succeeds
    login_resp = client.post(
        "/api/auth/login",
        json={"email": "alice@example.com", "password": "Password123"},
    )
    assert login_resp.status_code == 200
    assert "token" in login_resp.get_json()

    # Profile update succeeds
    prof_resp = client.put(
        "/api/auth/profile",
        headers=headers,
        json={"location": "Pune", "target_role": "Python Developer"},
    )
    assert prof_resp.status_code == 200
    assert prof_resp.get_json()["user"]["location"] == "Pune"


def test_pdf_upload_extraction_scoring_and_recommendations(client):
    headers = _register_and_login(client, email="riya@example.com", name="Riya Verma")
    pdf_bytes = _make_sample_pdf_bytes()

    resp = client.post(
        "/api/resumes/upload",
        headers=headers,
        data={"file": (io.BytesIO(pdf_bytes), "riya_resume.pdf")},
        content_type="multipart/form-data",
    )
    assert resp.status_code == 201
    payload = resp.get_json()

    parsed = payload["resume"]["parsed_data"]
    assert parsed["full_name"] == "Riya Verma"
    assert parsed["email"] == "riya.verma@example.com"
    assert "Python" in parsed["technical_skills"]
    assert "SQL" in parsed["technical_skills"]
    assert "Communication" in parsed["soft_skills"]
    assert len(parsed["education"]) >= 1
    assert len(parsed["projects"]) >= 1
    assert len(parsed["work_experience"]) >= 1
    assert len(parsed["certifications"]) >= 1

    analysis = payload["analysis"]
    assert 0 <= analysis["overall_score"] <= 100
    assert "not an official hiring" in analysis["score_disclaimer"].lower()
    assert len(analysis["strengths"]) >= 1
    assert len(analysis["suggestions"]) >= 1

    recs = payload["recommendations"]
    assert len(recs) > 0
    assert recs[0]["job"]["is_sample"] is True
    assert recs[0]["compatibility_score"] > 0


def test_docx_upload_and_truthful_missing_fields(client):
    headers = _register_and_login(client, email="karan@example.com", name="Karan Mehta")
    docx_bytes = _make_sample_docx_bytes()

    resp = client.post(
        "/api/resumes/upload",
        headers=headers,
        data={"file": (io.BytesIO(docx_bytes), "karan_resume.docx")},
        content_type="multipart/form-data",
    )
    assert resp.status_code == 201
    parsed = resp.get_json()["resume"]["parsed_data"]
    assert parsed["full_name"] == "Karan Mehta"
    assert "React" in parsed["technical_skills"]
    assert "MongoDB" in parsed["technical_skills"]
    # Should NOT fabricate certifications or work experience absent from DOCX
    assert parsed["work_experience"] == []
    assert parsed["certifications"] == []


def test_invalid_file_upload_rejected(client):
    headers = _register_and_login(client, email="sec@example.com")
    fake_pdf = b"This is plain text pretending to be a PDF"
    resp = client.post(
        "/api/resumes/upload",
        headers=headers,
        data={"file": (io.BytesIO(fake_pdf), "malicious.pdf")},
        content_type="multipart/form-data",
    )
    assert resp.status_code == 400


def test_user_data_isolation_and_history(client):
    h1 = _register_and_login(client, email="user1@example.com")
    h2 = _register_and_login(client, email="user2@example.com")

    up = client.post(
        "/api/resumes/upload",
        headers=h1,
        data={"file": (io.BytesIO(_make_sample_pdf_bytes()), "u1.pdf")},
        content_type="multipart/form-data",
    )
    resume_id = up.get_json()["resume"]["id"]

    # User 2 must NOT see User 1's resume
    forbidden_get = client.get(f"/api/resumes/{resume_id}", headers=h2)
    assert forbidden_get.status_code == 404

    # User 1 sees history
    hist = client.get("/api/resumes/history", headers=h1)
    assert hist.status_code == 200
    assert len(hist.get_json()["history"]) == 1


def test_skill_gap_analysis(client, app):
    headers = _register_and_login(client, email="gap@example.com")
    with app.app_context():
        da_job = Job.query.filter_by(category="Data Analyst").first()
        job_id = da_job.id

    resp = client.post(
        "/api/jobs/skill-gap",
        headers=headers,
        json={
            "job_id": job_id,
            "skills": ["Python", "Excel", "SQL", "HTML"],
        },
    )
    assert resp.status_code == 200
    data = resp.get_json()
    assert "Python" in data["matched_skills"]
    assert "SQL" in data["matched_skills"]
    assert "Power BI" in data["missing_skills"]
    assert len(data["learning_recommendations"]) == len(data["missing_skills"])


def test_admin_rbac_and_job_crud(client):
    user_headers = _register_and_login(client, email="normal@example.com")
    blocked = client.get("/api/admin/analytics", headers=user_headers)
    assert blocked.status_code == 403

    admin_login = client.post(
        "/api/auth/login",
        json={"email": "admin@resumeai.local", "password": "Admin@123"},
    )
    assert admin_login.status_code == 200
    admin_headers = {"Authorization": f"Bearer {admin_login.get_json()['token']}"}

    # Analytics
    analytics = client.get("/api/admin/analytics", headers=admin_headers)
    assert analytics.status_code == 200
    assert analytics.get_json()["summary"]["total_jobs"] >= 30

    # Create job
    created = client.post(
        "/api/admin/jobs",
        headers=admin_headers,
        json={
            "title": "Junior AI Engineer",
            "company_name": "CampusTech Demo",
            "category": "Machine Learning Engineer",
            "description": "Build NLP pipelines in Python and Scikit-learn.",
            "required_skills": ["Python", "NLP", "Scikit-learn"],
            "is_sample": True,
        },
    )
    assert created.status_code == 201
    new_job_id = created.get_json()["job"]["id"]

    # Update job
    updated = client.put(
        f"/api/admin/jobs/{new_job_id}",
        headers=admin_headers,
        json={"title": "Associate AI Engineer", "required_skills": ["Python", "NLP", "Flask"]},
    )
    assert updated.status_code == 200
    assert updated.get_json()["job"]["title"] == "Associate AI Engineer"

    # Delete job
    deleted = client.delete(f"/api/admin/jobs/{new_job_id}", headers=admin_headers)
    assert deleted.status_code == 200


def test_course_recommendations_and_catalog(client):
    headers = _register_and_login(client, email="courses@example.com")
    # Upload resume so missing skills exist
    up = client.post(
        "/api/resumes/upload",
        headers=headers,
        data={"file": (io.BytesIO(_make_sample_pdf_bytes()), "riya_courses.pdf")},
        content_type="multipart/form-data",
    )
    assert up.status_code == 201
    assert len(up.get_json()["recommended_courses"]) > 0

    # Course catalog from Coursera CSVs
    cat = client.get("/api/courses?limit=10")
    assert cat.status_code == 200
    cat_data = cat.get_json()
    assert cat_data["total_catalog"] >= 600
    assert len(cat_data["courses"]) == 10

    # Custom missing skills recommendation
    rec = client.post(
        "/api/courses/recommendations",
        headers=headers,
        json={"missing_skills": ["Power BI", "Statistics", "SQL"], "target_role": "Data Analyst"},
    )
    assert rec.status_code == 200
    rec_data = rec.get_json()
    assert len(rec_data["recommendations"]) > 0
    first_course = rec_data["recommendations"][0]["course"]
    assert first_course["title"]
    assert isinstance(first_course["skills_covered"], list)


def test_placement_analytics_module(client):
    headers = _register_and_login(client, email="place@example.com")
    resp = client.get("/api/placement/analytics", headers=headers)
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["total_dataset_rows"] == 9000
    assert data["summary"]["total_students"] == 9000
    assert 0 < data["summary"]["placement_rate"] < 100
    assert data["summary"]["avg_salary_lpa"] > 0
    assert len(data["placement_by_branch"]) == 6
    assert len(data["skills_vs_salary"]) == 4

    # Filtered by branch
    cse = client.get("/api/placement/analytics?branch=CSE", headers=headers)
    assert cse.status_code == 200
    assert cse.get_json()["summary"]["total_students"] < 9000


def test_job_categories_and_role_identification(client):
    headers = _register_and_login(client, email="roles@example.com")
    cats = client.get("/api/jobs/categories")
    assert cats.status_code == 200
    cat_names = {c["category"] for c in cats.get_json()["categories"]}
    assert "Power BI Developer" in cat_names
    assert len(cat_names) >= 10

    up = client.post(
        "/api/resumes/upload",
        headers=headers,
        data={"file": (io.BytesIO(_make_sample_pdf_bytes()), "riya_roles.pdf")},
        content_type="multipart/form-data",
    )
    assert up.status_code == 201
    assert len(up.get_json()["identified_roles"]) > 0

    roles_resp = client.get("/api/jobs/role-identification", headers=headers)
    assert roles_resp.status_code == 200
    roles_data = roles_resp.get_json()
    assert roles_data["dataset_name"] == "job_title_des.csv"
    assert len(roles_data["roles"]) >= 5


def test_six_new_upgrade_features(client, app):
    headers = _register_and_login(client, email="upgrade@example.com")

    # Upload resume #1 (with weak bullets)
    doc1 = Document()
    doc1.add_paragraph("Rohan Kulkarni")
    doc1.add_paragraph("rohan@example.com | 9876501234")
    doc1.add_paragraph("EDUCATION")
    doc1.add_paragraph("B.Sc. Computer Science, CGPA: 8.4")
    doc1.add_paragraph("SKILLS")
    doc1.add_paragraph("Python, SQL, Excel")
    doc1.add_paragraph("EXPERIENCE")
    doc1.add_paragraph("- Worked on sales data reports for internal team.")
    doc1.add_paragraph("- Responsible for maintaining SQL scripts.")
    b1 = io.BytesIO()
    doc1.save(b1)
    b1.seek(0)

    up1 = client.post(
        "/api/resumes/upload",
        headers=headers,
        data={"file": (b1, "rohan_v1.docx")},
        content_type="multipart/form-data",
    )
    assert up1.status_code == 201
    p1 = up1.get_json()
    a1_id = p1["analysis"]["id"]

    # Feature 6: Weak Bullet-Point Rewriter
    assert len(p1["bullet_rewrites"]) >= 1
    assert any("Worked on" in item["original"] or "Responsible for" in item["original"] for item in p1["bullet_rewrites"])

    # Upload resume #2 (stronger skills & projects)
    up2 = client.post(
        "/api/resumes/upload",
        headers=headers,
        data={"file": (io.BytesIO(_make_sample_pdf_bytes()), "rohan_v2.pdf")},
        content_type="multipart/form-data",
    )
    assert up2.status_code == 201
    a2_id = up2.get_json()["analysis"]["id"]

    # Feature 1: Custom JD Matcher
    jd_resp = client.post(
        "/api/jobs/custom-jd-match",
        headers=headers,
        json={
            "analysis_id": a2_id,
            "jd_text": "Hiring Data Analyst with Python, SQL, Power BI, Excel, Statistics, and Tableau experience.",
        },
    )
    assert jd_resp.status_code == 200
    jd_data = jd_resp.get_json()
    assert jd_data["custom_jd_match_score"] > 0
    assert "Python" in jd_data["matched_keywords"]
    assert "Power BI" in jd_data["missing_critical_keywords"]

    # Feature 2: Expected Salary Predictor
    sal_resp = client.post(
        "/api/placement/predict-salary",
        headers=headers,
        json={
            "cgpa": 8.5,
            "technical_skills_count": 10,
            "projects_count": 3,
            "internships_count": 1,
            "target_role": "Data Analyst",
        },
    )
    assert sal_resp.status_code == 200
    sal_data = sal_resp.get_json()
    assert sal_data["range_low_lpa"] < sal_data["predicted_lpa"] < sal_data["range_high_lpa"]
    assert len(sal_data["benchmarks"]) == 4

    # Feature 3: Downloadable PDF Report
    pdf_resp = client.get(f"/api/resumes/analysis/{a2_id}/export-pdf", headers=headers)
    assert pdf_resp.status_code == 200
    assert pdf_resp.mimetype == "application/pdf"
    assert pdf_resp.data.startswith(b"%PDF")

    # Feature 4: Before vs After Resume Comparison
    cmp_resp = client.get(f"/api/resumes/compare?first_id={a1_id}&second_id={a2_id}", headers=headers)
    assert cmp_resp.status_code == 200
    cmp_data = cmp_resp.get_json()
    assert cmp_data["overall_delta"] > 0
    assert len(cmp_data["newly_added_skills"]) >= 1

    # Feature 5: TPO Bulk Ranking Mode (multi-file upload)
    tpo_resp = client.post(
        "/api/tpo/rank",
        headers=headers,
        data={
            "custom_jd": "Looking for Data Analyst with Python, SQL, Excel, and Pandas.",
            "files": [
                (io.BytesIO(_make_sample_pdf_bytes()), "candidate_da.pdf"),
                (io.BytesIO(_make_sample_docx_bytes()), "candidate_fs.docx"),
            ],
        },
        content_type="multipart/form-data",
    )
    assert tpo_resp.status_code == 200
    tpo_data = tpo_resp.get_json()
    assert tpo_data["total_processed"] == 2
    assert tpo_data["candidates"][0]["rank"] == 1
    assert tpo_data["candidates"][0]["match_percentage"] >= tpo_data["candidates"][1]["match_percentage"]
