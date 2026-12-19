"""Coursera Course Catalog & Personalized Course Recommendation REST API routes."""
import json
from flask import Blueprint, g, jsonify, request
from app.extensions import db
from app.models import Course, CourseRecommendation, Job, ResumeAnalysis
from app.services.course_recommender import recommend_courses
from app.utils.auth_decorators import token_required

courses_bp = Blueprint("courses", __name__, url_prefix="/api/courses")


@courses_bp.route("", methods=["GET"])
def list_courses():
    search = (request.args.get("search") or "").strip().lower()
    level = (request.args.get("level") or "").strip()
    limit = min(max(request.args.get("limit", default=40, type=int), 1), 150)

    query = Course.query
    if level and level.lower() != "all":
        query = query.filter(Course.difficulty.ilike(level))

    all_courses = query.order_by(Course.rating.desc().nullslast(), Course.id.asc()).all()
    if search:
        all_courses = [
            c
            for c in all_courses
            if search in c.title.lower()
            or search in c.organization.lower()
            or search in c.skills_text.lower()
            or (c.description and search in c.description.lower())
        ]

    levels = sorted({c.difficulty for c in Course.query.all() if c.difficulty})
    return jsonify({
        "courses": [c.to_dict() for c in all_courses[:limit]],
        "total_matching": len(all_courses),
        "total_catalog": Course.query.count(),
        "levels": levels,
        "dataset_notice": "Courses loaded from coursera_course_dataset_v2_no_null.csv and coursera_course_dataset_v3.csv without fabricated ratings or URLs.",
    }), 200


@courses_bp.route("/recommendations", methods=["GET", "POST"])
@token_required
def get_course_recommendations():
    data = request.get_json(silent=True) or {} if request.method == "POST" else {}
    analysis_id = data.get("analysis_id") or request.args.get("analysis_id", type=int)
    job_id = data.get("job_id") or request.args.get("job_id", type=int)
    level_filter = (data.get("level") or request.args.get("level") or "").strip()
    search_query = (data.get("search") or request.args.get("search") or "").strip()
    custom_missing = data.get("missing_skills")
    custom_role = (data.get("target_role") or request.args.get("target_role") or "").strip()

    user = g.current_user
    analysis = None
    if analysis_id:
        analysis = ResumeAnalysis.query.filter_by(id=analysis_id, user_id=user.id).first()
    else:
        analysis = (
            ResumeAnalysis.query.filter_by(user_id=user.id)
            .order_by(ResumeAnalysis.analyzed_at.desc())
            .first()
        )

    missing_skills = []
    target_role = custom_role or (user.target_role or "")
    interests = user.interests or []

    if isinstance(custom_missing, list) and custom_missing:
        missing_skills = [str(s).strip() for s in custom_missing if str(s).strip()]
    elif job_id:
        job = db.session.get(Job, job_id)
        if job:
            target_role = target_role or job.category
            req_skills = [r.skill_name for r in job.requirements]
            if analysis:
                cand = {s.lower() for s in (analysis.to_dict()["technical_skills"] + analysis.to_dict()["soft_skills"])}
                missing_skills = [r for r in req_skills if r.lower() not in cand]
            else:
                missing_skills = req_skills
    elif analysis:
        missing_skills = analysis.to_dict().get("missing_skills", [])

    courses = Course.query.all()
    recs = recommend_courses(
        missing_skills=missing_skills,
        courses=courses,
        target_role=target_role,
        interests=interests,
        level_filter=level_filter,
        search_query=search_query,
        top_n=15,
    )

    # Persist recommendations when tied to an analysis and unfiltered browse
    if analysis and not search_query and not level_filter and recs:
        CourseRecommendation.query.filter_by(analysis_id=analysis.id, user_id=user.id).delete()
        for item in recs[:8]:
            db.session.add(
                CourseRecommendation(
                    user_id=user.id,
                    analysis_id=analysis.id,
                    course_id=item["course_id"],
                    job_id=job_id if job_id else None,
                    match_score=item["match_score"],
                    matched_missing_skills_json=json.dumps(item["matched_missing_skills"]),
                    reason=item["reason"],
                )
            )
        db.session.commit()

    levels = sorted({c.difficulty for c in courses if c.difficulty})
    return jsonify({
        "recommendations": recs,
        "missing_skills_used": missing_skills,
        "target_role": target_role,
        "interests": interests,
        "levels": levels,
        "total_catalog": len(courses),
        "dataset_notice": "Personalized recommendations generated from local Coursera CSV datasets based on missing resume skills, target role, and interests.",
    }), 200
