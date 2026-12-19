"""Jobs, TF-IDF Recommendations, and Skill Gap Analysis REST API routes."""
from flask import Blueprint, current_app, g, jsonify, request
from sqlalchemy import func
from app.extensions import db
from app.models import Job, JobRecommendation, Resume, ResumeAnalysis, Skill
from app.services.job_recommender import identify_job_roles, match_custom_jd, recommend_jobs
from app.services.skill_gap_service import analyze_skill_gap
from app.utils.auth_decorators import token_required

jobs_bp = Blueprint("jobs", __name__, url_prefix="/api/jobs")


@jobs_bp.route("", methods=["GET"])
def list_jobs():
    category = (request.args.get("category") or "").strip()
    search = (request.args.get("search") or "").strip().lower()

    query = Job.query.filter_by(is_active=True)
    if category and category.lower() != "all":
        query = query.filter(func.lower(Job.category) == category.lower())

    jobs = query.order_by(Job.category.asc(), Job.id.asc()).all()
    if search:
        jobs = [
            j
            for j in jobs
            if search in j.title.lower()
            or search in j.description.lower()
            or search in j.company_name.lower()
            or any(search in req.skill_name.lower() for req in j.requirements)
        ]

    return jsonify({
        "jobs": [j.to_dict() for j in jobs],
        "total": len(jobs),
        "dataset_notice": "Jobs marked 'Sample Data' are seeded academic sample openings for demonstration.",
    }), 200


@jobs_bp.route("/categories", methods=["GET"])
def list_categories():
    rows = (
        db.session.query(Job.category, func.count(Job.id))
        .filter(Job.is_active.is_(True))
        .group_by(Job.category)
        .order_by(Job.category.asc())
        .all()
    )
    categories = [{"category": cat, "count": count} for cat, count in rows]
    return jsonify({"categories": categories}), 200


@jobs_bp.route("/skills", methods=["GET"])
def list_skills():
    skills = Skill.query.order_by(Skill.category.asc(), Skill.name.asc()).all()
    return jsonify({"skills": [s.to_dict() for s in skills]}), 200


@jobs_bp.route("/recommendations", methods=["GET"])
@token_required
def get_job_recommendations():
    analysis_id = request.args.get("analysis_id", type=int)
    category = (request.args.get("category") or "").strip()

    if analysis_id:
        analysis = ResumeAnalysis.query.filter_by(id=analysis_id, user_id=g.current_user.id).first()
    else:
        analysis = (
            ResumeAnalysis.query.filter_by(user_id=g.current_user.id)
            .order_by(ResumeAnalysis.analyzed_at.desc())
            .first()
        )

    if not analysis:
        return jsonify({
            "recommendations": [],
            "analysis": None,
            "message": "Upload and analyze a resume first to generate personalized TF-IDF job recommendations.",
        }), 200

    resume = Resume.query.filter_by(id=analysis.resume_id, user_id=g.current_user.id).first()
    active_jobs = Job.query.filter_by(is_active=True).all()
    if category and category.lower() != "all":
        filtered_jobs = [j for j in active_jobs if j.category.lower() == category.lower()]
    else:
        filtered_jobs = active_jobs

    # Compute fresh TF-IDF + Cosine Similarity scores against active jobs
    ranked = recommend_jobs(
        resume.parsed_data if resume else {},
        resume.extracted_text if resume else "",
        filtered_jobs,
        user=g.current_user,
        top_n=len(filtered_jobs),
    )

    results = [
        {
            "job_id": item["job_id"],
            "compatibility_score": item["compatibility_score"],
            "tfidf_similarity": round(item["tfidf_similarity"] * 100, 1),
            "skill_match_ratio": round(item["skill_match_ratio"] * 100, 1),
            "education_match_score": round(item.get("education_match_score", 0.6) * 100, 1),
            "experience_match_score": round(item.get("experience_match_score", 0.8) * 100, 1),
            "matching_skills": item["matching_skills"],
            "missing_skills": item["missing_skills"],
            "job": item["job"].to_dict(),
        }
        for item in ranked
    ]

    identified_roles = []
    if resume:
        identified_roles = identify_job_roles(
            resume.extracted_text,
            analysis.to_dict().get("technical_skills", []),
            current_app.config.get("DATASETS_DIR"),
            top_n=5,
        )

    return jsonify({
        "analysis_id": analysis.id,
        "resume_filename": resume.original_filename if resume else None,
        "recommendations": results,
        "identified_roles": identified_roles,
        "dataset_notice": "Sample job openings below are academic sample datasets ranked using TF-IDF, Cosine Similarity, Skill, Education, and Experience matching. Role identification uses job_title_des.csv.",
    }), 200


@jobs_bp.route("/role-identification", methods=["GET"])
@token_required
def role_identification():
    analysis_id = request.args.get("analysis_id", type=int)
    if analysis_id:
        analysis = ResumeAnalysis.query.filter_by(id=analysis_id, user_id=g.current_user.id).first()
    else:
        analysis = (
            ResumeAnalysis.query.filter_by(user_id=g.current_user.id)
            .order_by(ResumeAnalysis.analyzed_at.desc())
            .first()
        )
    if not analysis:
        return jsonify({"roles": [], "message": "Upload a resume first to identify matching industry roles."}), 200

    resume = Resume.query.filter_by(id=analysis.resume_id, user_id=g.current_user.id).first()
    roles = identify_job_roles(
        resume.extracted_text if resume else "",
        analysis.to_dict().get("technical_skills", []),
        current_app.config.get("DATASETS_DIR"),
        top_n=8,
    )
    return jsonify({
        "roles": roles,
        "dataset_name": "job_title_des.csv",
        "resume_filename": resume.original_filename if resume else None,
    }), 200


@jobs_bp.route("/skill-gap", methods=["POST"])
@token_required
def skill_gap_analysis():
    data = request.get_json(silent=True) or {}
    job_id = data.get("job_id")
    analysis_id = data.get("analysis_id")
    custom_skills = data.get("skills")

    if not job_id:
        return jsonify({"error": "Please select a target job (job_id)."}), 400

    job = db.session.get(Job, job_id)
    if not job:
        return jsonify({"error": "Selected job was not found."}), 404

    candidate_skills = []
    source_label = "Latest Resume"

    if isinstance(custom_skills, list) and custom_skills:
        candidate_skills = [str(s).strip() for s in custom_skills if str(s).strip()]
        source_label = "Custom Skill Selection"
    else:
        if analysis_id:
            analysis = ResumeAnalysis.query.filter_by(id=analysis_id, user_id=g.current_user.id).first()
        else:
            analysis = (
                ResumeAnalysis.query.filter_by(user_id=g.current_user.id)
                .order_by(ResumeAnalysis.analyzed_at.desc())
                .first()
            )
        if analysis:
            analysis_dict = analysis.to_dict()
            candidate_skills = analysis_dict["technical_skills"] + analysis_dict["soft_skills"]
            source_label = f"Analysis #{analysis.id}"
        else:
            source_label = "No Resume Analyzed Yet"

    skills_catalog = Skill.query.all()
    gap_result = analyze_skill_gap(candidate_skills, job, skills_catalog)
    gap_result["source"] = source_label
    return jsonify(gap_result), 200


@jobs_bp.route("/custom-jd-match", methods=["POST"])
@token_required
def custom_jd_match():
    data = request.get_json(silent=True) or {}
    jd_text = (data.get("jd_text") or "").strip()
    analysis_id = data.get("analysis_id")

    if len(jd_text) < 15:
        return jsonify({"error": "Please paste a job description of at least 15 characters."}), 400

    if analysis_id:
        analysis = ResumeAnalysis.query.filter_by(id=analysis_id, user_id=g.current_user.id).first()
    else:
        analysis = (
            ResumeAnalysis.query.filter_by(user_id=g.current_user.id)
            .order_by(ResumeAnalysis.analyzed_at.desc())
            .first()
        )

    if not analysis:
        return jsonify({"error": "Please upload and analyze a resume first before matching a custom JD."}), 400

    resume = Resume.query.filter_by(id=analysis.resume_id, user_id=g.current_user.id).first()
    skills_catalog = Skill.query.all()
    try:
        result = match_custom_jd(
            resume.parsed_data if resume else {},
            resume.extracted_text if resume else "",
            jd_text,
            skills_catalog,
        )
        result["resume_filename"] = resume.original_filename if resume else None
        result["analysis_id"] = analysis.id
        return jsonify(result), 200
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
