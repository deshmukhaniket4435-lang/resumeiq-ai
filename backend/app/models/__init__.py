"""SQLAlchemy database models for the AI-Based Resume Analyzer & Job Recommendation System."""
from datetime import datetime, timezone
import json
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db


def utc_now():
    return datetime.now(timezone.utc)


def _loads(raw, default):
    if not raw:
        return default
    try:
        return json.loads(raw)
    except (ValueError, TypeError):
        return default


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="user")  # 'user' or 'admin'
    phone = db.Column(db.String(30), nullable=True)
    location = db.Column(db.String(120), nullable=True)
    education_level = db.Column(db.String(120), nullable=True)
    experience_years = db.Column(db.Float, nullable=False, default=0.0)
    target_role = db.Column(db.String(100), nullable=True)
    interests_json = db.Column(db.Text, nullable=True, default="[]")
    bio = db.Column(db.Text, nullable=True)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    updated_at = db.Column(db.DateTime, nullable=False, default=utc_now, onupdate=utc_now)

    resumes = db.relationship("Resume", back_populates="user", cascade="all, delete-orphan", lazy=True)
    analyses = db.relationship("ResumeAnalysis", back_populates="user", cascade="all, delete-orphan", lazy=True)
    recommendations = db.relationship("JobRecommendation", back_populates="user", cascade="all, delete-orphan", lazy=True)
    course_recommendations = db.relationship("CourseRecommendation", back_populates="user", cascade="all, delete-orphan", lazy=True)
    history_entries = db.relationship("AnalysisHistory", back_populates="user", cascade="all, delete-orphan", lazy=True)

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    @property
    def interests(self):
        return _loads(self.interests_json, [])

    @interests.setter
    def interests(self, value):
        self.interests_json = json.dumps(value or [])

    def to_dict(self):
        return {
            "id": self.id,
            "full_name": self.full_name,
            "email": self.email,
            "role": self.role,
            "phone": self.phone,
            "location": self.location,
            "education_level": self.education_level,
            "experience_years": self.experience_years,
            "target_role": self.target_role,
            "interests": self.interests,
            "bio": self.bio,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class Resume(db.Model):
    __tablename__ = "resumes"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    original_filename = db.Column(db.String(255), nullable=False)
    stored_filename = db.Column(db.String(255), nullable=False, unique=True)
    file_type = db.Column(db.String(15), nullable=False)  # 'pdf' or 'docx'
    file_size = db.Column(db.Integer, nullable=False)
    extracted_text = db.Column(db.Text, nullable=False)
    parsed_data_json = db.Column(db.Text, nullable=False, default="{}")
    uploaded_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    user = db.relationship("User", back_populates="resumes")
    analyses = db.relationship("ResumeAnalysis", back_populates="resume", cascade="all, delete-orphan", lazy=True)
    history_entries = db.relationship("AnalysisHistory", back_populates="resume", cascade="all, delete-orphan", lazy=True)

    @property
    def parsed_data(self):
        return _loads(self.parsed_data_json, {})

    def to_dict(self, include_text=False):
        data = {
            "id": self.id,
            "user_id": self.user_id,
            "original_filename": self.original_filename,
            "file_type": self.file_type,
            "file_size": self.file_size,
            "parsed_data": self.parsed_data,
            "uploaded_at": self.uploaded_at.isoformat() if self.uploaded_at else None,
        }
        if include_text:
            data["extracted_text"] = self.extracted_text
        return data


class ResumeAnalysis(db.Model):
    __tablename__ = "resume_analysis"

    id = db.Column(db.Integer, primary_key=True)
    resume_id = db.Column(db.Integer, db.ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    overall_score = db.Column(db.Float, nullable=False)
    technical_skills_score = db.Column(db.Float, nullable=False)
    education_score = db.Column(db.Float, nullable=False)
    project_score = db.Column(db.Float, nullable=False)
    experience_score = db.Column(db.Float, nullable=False)

    technical_skills_json = db.Column(db.Text, nullable=False, default="[]")
    soft_skills_json = db.Column(db.Text, nullable=False, default="[]")
    missing_skills_json = db.Column(db.Text, nullable=False, default="[]")
    strengths_json = db.Column(db.Text, nullable=False, default="[]")
    weaknesses_json = db.Column(db.Text, nullable=False, default="[]")
    suggestions_json = db.Column(db.Text, nullable=False, default="[]")
    keywords_json = db.Column(db.Text, nullable=False, default="[]")
    section_metrics_json = db.Column(db.Text, nullable=False, default="{}")
    score_disclaimer = db.Column(
        db.String(300),
        nullable=False,
        default="Estimated AI evaluation for career guidance only — not an official hiring or ATS score.",
    )
    analyzed_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    resume = db.relationship("Resume", back_populates="analyses")
    user = db.relationship("User", back_populates="analyses")
    recommendations = db.relationship("JobRecommendation", back_populates="analysis", cascade="all, delete-orphan", lazy=True)
    course_recommendations = db.relationship("CourseRecommendation", back_populates="analysis", cascade="all, delete-orphan", lazy=True)
    history_entries = db.relationship("AnalysisHistory", back_populates="analysis", cascade="all, delete-orphan", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "resume_id": self.resume_id,
            "user_id": self.user_id,
            "overall_score": round(self.overall_score, 1),
            "technical_skills_score": round(self.technical_skills_score, 1),
            "education_score": round(self.education_score, 1),
            "project_score": round(self.project_score, 1),
            "experience_score": round(self.experience_score, 1),
            "technical_skills": _loads(self.technical_skills_json, []),
            "soft_skills": _loads(self.soft_skills_json, []),
            "missing_skills": _loads(self.missing_skills_json, []),
            "strengths": _loads(self.strengths_json, []),
            "weaknesses": _loads(self.weaknesses_json, []),
            "suggestions": _loads(self.suggestions_json, []),
            "keywords": _loads(self.keywords_json, []),
            "section_metrics": _loads(self.section_metrics_json, {}),
            "score_disclaimer": self.score_disclaimer,
            "analyzed_at": self.analyzed_at.isoformat() if self.analyzed_at else None,
        }


class Skill(db.Model):
    __tablename__ = "skills"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    normalized_name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    category = db.Column(db.String(50), nullable=False)  # 'technical', 'soft', 'data', 'web', 'database', 'cloud'
    aliases_json = db.Column(db.Text, nullable=False, default="[]")
    learning_resources_json = db.Column(db.Text, nullable=False, default="[]")
    description = db.Column(db.Text, nullable=True)

    job_requirements = db.relationship("JobRequirement", back_populates="skill", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "normalized_name": self.normalized_name,
            "category": self.category,
            "aliases": _loads(self.aliases_json, []),
            "learning_resources": _loads(self.learning_resources_json, []),
            "description": self.description,
        }


class Job(db.Model):
    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    company_name = db.Column(db.String(150), nullable=False)
    category = db.Column(db.String(100), nullable=False, index=True)
    location = db.Column(db.String(120), nullable=False, default="Remote / Hybrid")
    experience_level = db.Column(db.String(60), nullable=False, default="Entry Level (0-2 yrs)")
    salary_range = db.Column(db.String(80), nullable=True)
    description = db.Column(db.Text, nullable=False)
    is_sample = db.Column(db.Boolean, nullable=False, default=True)
    source = db.Column(db.String(50), nullable=False, default="sample")
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)
    updated_at = db.Column(db.DateTime, nullable=False, default=utc_now, onupdate=utc_now)

    requirements = db.relationship("JobRequirement", back_populates="job", cascade="all, delete-orphan", lazy=True)
    recommendations = db.relationship("JobRecommendation", back_populates="job", cascade="all, delete-orphan", lazy=True)
    course_recommendations = db.relationship("CourseRecommendation", back_populates="job", cascade="all, delete-orphan", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "company_name": self.company_name,
            "category": self.category,
            "location": self.location,
            "experience_level": self.experience_level,
            "salary_range": self.salary_range,
            "description": self.description,
            "is_sample": self.is_sample,
            "source": self.source,
            "sample_label": "Sample Dataset Opening (For Academic Demo)" if self.is_sample else "Admin Managed Role",
            "is_active": self.is_active,
            "required_skills": [req.skill_name for req in self.requirements],
            "requirements": [req.to_dict() for req in self.requirements],
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class JobRequirement(db.Model):
    __tablename__ = "job_requirements"

    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False, index=True)
    skill_id = db.Column(db.Integer, db.ForeignKey("skills.id", ondelete="SET NULL"), nullable=True, index=True)
    skill_name = db.Column(db.String(100), nullable=False)
    is_mandatory = db.Column(db.Boolean, nullable=False, default=True)
    weight = db.Column(db.Float, nullable=False, default=1.0)

    job = db.relationship("Job", back_populates="requirements")
    skill = db.relationship("Skill", back_populates="job_requirements")

    def to_dict(self):
        return {
            "id": self.id,
            "job_id": self.job_id,
            "skill_id": self.skill_id,
            "skill_name": self.skill_name,
            "is_mandatory": self.is_mandatory,
            "weight": self.weight,
        }


class JobRecommendation(db.Model):
    __tablename__ = "job_recommendations"

    id = db.Column(db.Integer, primary_key=True)
    analysis_id = db.Column(db.Integer, db.ForeignKey("resume_analysis.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False, index=True)

    compatibility_score = db.Column(db.Float, nullable=False)
    tfidf_similarity = db.Column(db.Float, nullable=False)
    skill_match_ratio = db.Column(db.Float, nullable=False)
    education_match_score = db.Column(db.Float, nullable=False, default=0.5)
    experience_match_score = db.Column(db.Float, nullable=False, default=0.8)
    matching_skills_json = db.Column(db.Text, nullable=False, default="[]")
    missing_skills_json = db.Column(db.Text, nullable=False, default="[]")
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    analysis = db.relationship("ResumeAnalysis", back_populates="recommendations")
    user = db.relationship("User", back_populates="recommendations")
    job = db.relationship("Job", back_populates="recommendations")

    def to_dict(self):
        job_data = self.job.to_dict() if self.job else {}
        return {
            "id": self.id,
            "analysis_id": self.analysis_id,
            "user_id": self.user_id,
            "job_id": self.job_id,
            "compatibility_score": round(self.compatibility_score, 1),
            "tfidf_similarity": round(self.tfidf_similarity * 100, 1),
            "skill_match_ratio": round(self.skill_match_ratio * 100, 1),
            "education_match_score": round(self.education_match_score * 100, 1),
            "experience_match_score": round(self.experience_match_score * 100, 1),
            "matching_skills": _loads(self.matching_skills_json, []),
            "missing_skills": _loads(self.missing_skills_json, []),
            "job": job_data,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class Course(db.Model):
    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False, index=True)
    organization = db.Column(db.String(150), nullable=False)
    skills_text = db.Column(db.Text, nullable=False, default="")
    skills_list_json = db.Column(db.Text, nullable=False, default="[]")
    rating = db.Column(db.Float, nullable=True)
    review_count = db.Column(db.String(50), nullable=True)
    difficulty = db.Column(db.String(60), nullable=True)
    course_type = db.Column(db.String(80), nullable=True)
    duration = db.Column(db.String(80), nullable=True)
    course_url = db.Column(db.String(500), nullable=True)
    students_enrolled = db.Column(db.String(50), nullable=True)
    description = db.Column(db.Text, nullable=True)
    source_dataset = db.Column(db.String(100), nullable=False, default="coursera_course_dataset")
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    recommendations = db.relationship("CourseRecommendation", back_populates="course", cascade="all, delete-orphan", lazy=True)

    @property
    def skills_list(self):
        return _loads(self.skills_list_json, [])

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "organization": self.organization,
            "skills_text": self.skills_text,
            "skills_covered": self.skills_list,
            "rating": self.rating,
            "review_count": self.review_count,
            "level": self.difficulty,
            "course_type": self.course_type,
            "duration": self.duration,
            "course_url": self.course_url,
            "students_enrolled": self.students_enrolled,
            "description": self.description,
            "source_dataset": self.source_dataset,
        }


class CourseRecommendation(db.Model):
    __tablename__ = "course_recommendations"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    analysis_id = db.Column(db.Integer, db.ForeignKey("resume_analysis.id", ondelete="CASCADE"), nullable=True, index=True)
    course_id = db.Column(db.Integer, db.ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, index=True)
    job_id = db.Column(db.Integer, db.ForeignKey("jobs.id", ondelete="SET NULL"), nullable=True, index=True)

    match_score = db.Column(db.Float, nullable=False, default=0.0)
    matched_missing_skills_json = db.Column(db.Text, nullable=False, default="[]")
    reason = db.Column(db.String(300), nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    user = db.relationship("User", back_populates="course_recommendations")
    analysis = db.relationship("ResumeAnalysis", back_populates="course_recommendations")
    course = db.relationship("Course", back_populates="recommendations")
    job = db.relationship("Job", back_populates="course_recommendations")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "analysis_id": self.analysis_id,
            "course_id": self.course_id,
            "job_id": self.job_id,
            "match_score": round(self.match_score, 1),
            "matched_missing_skills": _loads(self.matched_missing_skills_json, []),
            "reason": self.reason,
            "course": self.course.to_dict() if self.course else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


class AnalysisHistory(db.Model):
    __tablename__ = "analysis_history"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    resume_id = db.Column(db.Integer, db.ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False, index=True)
    analysis_id = db.Column(db.Integer, db.ForeignKey("resume_analysis.id", ondelete="CASCADE"), nullable=False, index=True)

    resume_filename = db.Column(db.String(255), nullable=False)
    overall_score = db.Column(db.Float, nullable=False)
    top_recommended_job = db.Column(db.String(150), nullable=True)
    top_compatibility = db.Column(db.Float, nullable=True)
    skills_count = db.Column(db.Integer, nullable=False, default=0)
    summary = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=utc_now)

    user = db.relationship("User", back_populates="history_entries")
    resume = db.relationship("Resume", back_populates="history_entries")
    analysis = db.relationship("ResumeAnalysis", back_populates="history_entries")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "resume_id": self.resume_id,
            "analysis_id": self.analysis_id,
            "resume_filename": self.resume_filename,
            "overall_score": round(self.overall_score, 1),
            "top_recommended_job": self.top_recommended_job,
            "top_compatibility": round(self.top_compatibility, 1) if self.top_compatibility is not None else None,
            "skills_count": self.skills_count,
            "summary": self.summary,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }
