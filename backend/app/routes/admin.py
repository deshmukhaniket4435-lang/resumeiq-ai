"""Administrator REST API routes protected by Role-Based Access Control."""
from collections import Counter
import json
from flask import Blueprint, g, jsonify, request
from sqlalchemy import func
from app.extensions import db
from app.models import Job, JobRequirement, Resume, ResumeAnalysis, Skill, User
from app.utils.auth_decorators import admin_required

admin_bp = Blueprint("admin", __name__, url_prefix="/api/admin")


@admin_bp.route("/analytics", methods=["GET"])
@admin_required
def get_admin_analytics():
    total_users = User.query.count()
    total_resumes = Resume.query.count()
    total_analyses = ResumeAnalysis.query.count()
    total_jobs = Job.query.count()
    active_jobs = Job.query.filter_by(is_active=True).count()

    avg_score = db.session.query(func.avg(ResumeAnalysis.overall_score)).scalar()
    avg_score = round(float(avg_score), 1) if avg_score is not None else 0.0

    jobs_by_category_rows = (
        db.session.query(Job.category, func.count(Job.id))
        .group_by(Job.category)
        .order_by(func.count(Job.id).desc())
        .all()
    )
    jobs_by_category = [{"category": c, "count": cnt} for c, cnt in jobs_by_category_rows]

    # Top extracted skills across all analyzed resumes
    skill_counter = Counter()
    for row in ResumeAnalysis.query.with_entities(ResumeAnalysis.technical_skills_json).all():
        try:
            skills = json.loads(row[0] or "[]")
            skill_counter.update(skills)
        except (ValueError, TypeError):
            continue

    top_skills = [{"skill": k, "count": v} for k, v in skill_counter.most_common(10)]

    recent_analyses = (
        ResumeAnalysis.query.order_by(ResumeAnalysis.analyzed_at.desc()).limit(10).all()
    )
    recent_list = []
    for a in recent_analyses:
        recent_list.append({
            "id": a.id,
            "user_name": a.user.full_name if a.user else "Unknown",
            "user_email": a.user.email if a.user else "Unknown",
            "resume_filename": a.resume.original_filename if a.resume else "Unknown",
            "overall_score": round(a.overall_score, 1),
            "analyzed_at": a.analyzed_at.isoformat() if a.analyzed_at else None,
        })

    return jsonify({
        "summary": {
            "total_users": total_users,
            "total_resumes": total_resumes,
            "total_analyses": total_analyses,
            "total_jobs": total_jobs,
            "active_jobs": active_jobs,
            "average_resume_score": avg_score,
        },
        "jobs_by_category": jobs_by_category,
        "top_extracted_skills": top_skills,
        "recent_analyses": recent_list,
    }), 200


@admin_bp.route("/users", methods=["GET"])
@admin_required
def list_users():
    users = User.query.order_by(User.created_at.desc()).all()
    result = []
    for u in users:
        data = u.to_dict()
        data["resumes_count"] = Resume.query.filter_by(user_id=u.id).count()
        data["analyses_count"] = ResumeAnalysis.query.filter_by(user_id=u.id).count()
        result.append(data)
    return jsonify({"users": result}), 200


@admin_bp.route("/users/<int:user_id>/status", methods=["PATCH"])
@admin_required
def toggle_user_status(user_id):
    if user_id == g.current_user.id:
        return jsonify({"error": "Administrators cannot deactivate their own account."}), 400
    user = db.session.get(User, user_id)
    if not user:
        return jsonify({"error": "User not found."}), 404

    data = request.get_json(silent=True) or {}
    if "is_active" in data:
        user.is_active = bool(data["is_active"])
    else:
        user.is_active = not user.is_active

    db.session.commit()
    return jsonify({"message": "User status updated.", "user": user.to_dict()}), 200


@admin_bp.route("/jobs", methods=["GET"])
@admin_required
def admin_list_jobs():
    jobs = Job.query.order_by(Job.created_at.desc(), Job.id.desc()).all()
    return jsonify({"jobs": [j.to_dict() for j in jobs]}), 200


@admin_bp.route("/jobs", methods=["POST"])
@admin_required
def create_job():
    data = request.get_json(silent=True) or {}
    title = (data.get("title") or "").strip()
    company_name = (data.get("company_name") or "").strip()
    category = (data.get("category") or "").strip()
    description = (data.get("description") or "").strip()
    required_skills = data.get("required_skills") or []

    if not title or not company_name or not category or not description:
        return jsonify({"error": "Title, company name, category, and description are required."}), 400
    if not isinstance(required_skills, list) or len(required_skills) == 0:
        return jsonify({"error": "At least one required skill must be specified."}), 400

    job = Job(
        title=title,
        company_name=company_name,
        category=category,
        location=(data.get("location") or "Remote / Hybrid").strip(),
        experience_level=(data.get("experience_level") or "Entry Level (0-2 yrs)").strip(),
        salary_range=(data.get("salary_range") or "").strip() or None,
        description=description,
        is_sample=bool(data.get("is_sample", True)),
        is_active=bool(data.get("is_active", True)),
    )
    db.session.add(job)
    db.session.flush()

    _sync_job_requirements(job, required_skills)
    db.session.commit()
    return jsonify({"message": "Job created successfully.", "job": job.to_dict()}), 201


@admin_bp.route("/jobs/<int:job_id>", methods=["PUT"])
@admin_required
def update_job(job_id):
    job = db.session.get(Job, job_id)
    if not job:
        return jsonify({"error": "Job not found."}), 404

    data = request.get_json(silent=True) or {}
    for field in ["title", "company_name", "category", "location", "experience_level", "salary_range", "description"]:
        if field in data and data[field] is not None:
            setattr(job, field, str(data[field]).strip())

    if "is_active" in data:
        job.is_active = bool(data["is_active"])
    if "is_sample" in data:
        job.is_sample = bool(data["is_sample"])

    if "required_skills" in data and isinstance(data["required_skills"], list):
        JobRequirement.query.filter_by(job_id=job.id).delete()
        _sync_job_requirements(job, data["required_skills"])

    db.session.commit()
    return jsonify({"message": "Job updated successfully.", "job": job.to_dict()}), 200


@admin_bp.route("/jobs/<int:job_id>", methods=["DELETE"])
@admin_required
def delete_job(job_id):
    job = db.session.get(Job, job_id)
    if not job:
        return jsonify({"error": "Job not found."}), 404

    db.session.delete(job)
    db.session.commit()
    return jsonify({"message": "Job deleted successfully."}), 200


@admin_bp.route("/categories", methods=["GET"])
@admin_required
def admin_list_categories():
    rows = (
        db.session.query(Job.category, func.count(Job.id))
        .group_by(Job.category)
        .order_by(Job.category.asc())
        .all()
    )
    return jsonify({
        "categories": [{"category": c, "job_count": cnt} for c, cnt in rows]
    }), 200


@admin_bp.route("/categories/rename", methods=["POST"])
@admin_required
def rename_category():
    data = request.get_json(silent=True) or {}
    old_name = (data.get("old_name") or "").strip()
    new_name = (data.get("new_name") or "").strip()

    if not old_name or not new_name:
        return jsonify({"error": "Both old_name and new_name are required."}), 400

    jobs = Job.query.filter(func.lower(Job.category) == old_name.lower()).all()
    if not jobs:
        return jsonify({"error": f"No jobs found in category '{old_name}'."}), 404

    for j in jobs:
        j.category = new_name
    db.session.commit()

    return jsonify({
        "message": f"Updated {len(jobs)} job(s) from '{old_name}' to '{new_name}'.",
        "updated_count": len(jobs),
    }), 200


def _sync_job_requirements(job: Job, skill_names: list):
    skill_lookup = {s.normalized_name: s for s in Skill.query.all()}
    seen = set()
    for idx, raw_name in enumerate(skill_names):
        clean_name = str(raw_name).strip()
        if not clean_name:
            continue
        norm = clean_name.lower()
        if norm in seen:
            continue
        seen.add(norm)
        skill_obj = skill_lookup.get(norm)
        req = JobRequirement(
            job_id=job.id,
            skill_id=skill_obj.id if skill_obj else None,
            skill_name=skill_obj.name if skill_obj else clean_name,
            is_mandatory=(idx < 4),
            weight=1.2 if idx < 3 else 1.0,
        )
        db.session.add(req)
