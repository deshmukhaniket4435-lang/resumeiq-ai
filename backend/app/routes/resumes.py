"""Resume Upload, Parsing, Analysis, Dashboard, and History REST API routes."""
import json
import os
from flask import Blueprint, current_app, g, jsonify, request, send_file
from app.extensions import db
from app.models import (
    AnalysisHistory,
    Course,
    CourseRecommendation,
    Job,
    JobRecommendation,
    Resume,
    ResumeAnalysis,
    Skill,
)
from app.services.bullet_rewriter import analyze_and_rewrite_bullets
from app.services.course_recommender import recommend_courses
from app.services.job_recommender import identify_job_roles, recommend_jobs
from app.services.pdf_report_service import generate_analysis_pdf
from app.services.resume_analyzer import analyze_resume
from app.services.resume_parser import extract_text_from_file, parse_resume_text
from app.utils.auth_decorators import token_required
from app.utils.file_security import validate_and_save_resume

resumes_bp = Blueprint("resumes", __name__, url_prefix="/api/resumes")


def _run_analysis_pipeline(resume: Resume, parsed_data: dict, user) -> tuple[ResumeAnalysis, list[JobRecommendation]]:
    """Run AI analysis and TF-IDF job recommendations and persist results."""
    active_jobs = Job.query.filter_by(is_active=True).all()
    analysis_result = analyze_resume(parsed_data, resume.extracted_text, user=user, jobs=active_jobs)

    analysis = ResumeAnalysis(
        resume_id=resume.id,
        user_id=user.id,
        overall_score=analysis_result["overall_score"],
        technical_skills_score=analysis_result["technical_skills_score"],
        education_score=analysis_result["education_score"],
        project_score=analysis_result["project_score"],
        experience_score=analysis_result["experience_score"],
        technical_skills_json=json.dumps(analysis_result["technical_skills"]),
        soft_skills_json=json.dumps(analysis_result["soft_skills"]),
        missing_skills_json=json.dumps(analysis_result["missing_skills"]),
        strengths_json=json.dumps(analysis_result["strengths"]),
        weaknesses_json=json.dumps(analysis_result["weaknesses"]),
        suggestions_json=json.dumps(analysis_result["suggestions"]),
        keywords_json=json.dumps(analysis_result["keywords"]),
        section_metrics_json=json.dumps(analysis_result["section_metrics"]),
        score_disclaimer=analysis_result["score_disclaimer"],
    )
    db.session.add(analysis)
    db.session.flush()

    recs = recommend_jobs(parsed_data, resume.extracted_text, active_jobs, user=user, top_n=12)
    rec_models = []
    for item in recs:
        rec = JobRecommendation(
            analysis_id=analysis.id,
            user_id=user.id,
            job_id=item["job_id"],
            compatibility_score=item["compatibility_score"],
            tfidf_similarity=item["tfidf_similarity"],
            skill_match_ratio=item["skill_match_ratio"],
            education_match_score=item.get("education_match_score", 0.6),
            experience_match_score=item.get("experience_match_score", 0.8),
            matching_skills_json=json.dumps(item["matching_skills"]),
            missing_skills_json=json.dumps(item["missing_skills"]),
        )
        db.session.add(rec)
        rec_models.append(rec)

    all_courses = Course.query.all()
    course_recs = recommend_courses(
        missing_skills=analysis_result.get("missing_skills", []),
        courses=all_courses,
        target_role=getattr(user, "target_role", "") or "",
        interests=getattr(user, "interests", []) or [],
        top_n=6,
    )
    for c_item in course_recs:
        db.session.add(
            CourseRecommendation(
                user_id=user.id,
                analysis_id=analysis.id,
                course_id=c_item["course_id"],
                match_score=c_item["match_score"],
                matched_missing_skills_json=json.dumps(c_item["matched_missing_skills"]),
                reason=c_item["reason"],
            )
        )

    top_job_title = recs[0]["job"].title if recs else None
    top_compat = recs[0]["compatibility_score"] if recs else None
    total_skills = len(analysis_result["technical_skills"]) + len(analysis_result["soft_skills"])

    history = AnalysisHistory(
        user_id=user.id,
        resume_id=resume.id,
        analysis_id=analysis.id,
        resume_filename=resume.original_filename,
        overall_score=analysis_result["overall_score"],
        top_recommended_job=top_job_title,
        top_compatibility=top_compat,
        skills_count=total_skills,
        summary=(
            f"Extracted {len(analysis_result['technical_skills'])} technical & "
            f"{len(analysis_result['soft_skills'])} soft skills. "
            f"Estimated score: {analysis_result['overall_score']}/100."
        ),
    )
    db.session.add(history)
    db.session.commit()
    return analysis, rec_models


@resumes_bp.route("/upload", methods=["POST"])
@token_required
def upload_resume():
    if "file" not in request.files:
        return jsonify({"error": "No resume file was uploaded under form field 'file'."}), 400

    file_storage = request.files["file"]
    upload_folder = current_app.config["UPLOAD_FOLDER"]
    max_bytes = current_app.config["MAX_CONTENT_LENGTH"]

    saved_meta = None
    try:
        saved_meta = validate_and_save_resume(file_storage, upload_folder, max_bytes)
        extracted_text = extract_text_from_file(saved_meta["stored_path"], saved_meta["file_type"])
    except ValueError as exc:
        if saved_meta and os.path.exists(saved_meta["stored_path"]):
            os.remove(saved_meta["stored_path"])
        return jsonify({"error": str(exc)}), 400
    except Exception as exc:
        if saved_meta and os.path.exists(saved_meta["stored_path"]):
            os.remove(saved_meta["stored_path"])
        return jsonify({"error": f"Failed to parse resume file: {str(exc)}"}), 400

    skills_catalog = Skill.query.all()
    parsed_data = parse_resume_text(extracted_text, skills_catalog)

    resume = Resume(
        user_id=g.current_user.id,
        original_filename=saved_meta["original_filename"],
        stored_filename=saved_meta["stored_filename"],
        file_type=saved_meta["file_type"],
        file_size=saved_meta["file_size"],
        extracted_text=extracted_text,
        parsed_data_json=json.dumps(parsed_data),
    )
    db.session.add(resume)
    db.session.flush()

    analysis, rec_models = _run_analysis_pipeline(resume, parsed_data, g.current_user)
    identified_roles = identify_job_roles(
        extracted_text,
        parsed_data.get("technical_skills", []) + parsed_data.get("soft_skills", []),
        current_app.config.get("DATASETS_DIR"),
        top_n=5,
    )
    course_recs = (
        CourseRecommendation.query.filter_by(analysis_id=analysis.id, user_id=g.current_user.id)
        .order_by(CourseRecommendation.match_score.desc())
        .all()
    )

    bullet_rewrites = analyze_and_rewrite_bullets(extracted_text, parsed_data)

    return jsonify({
        "message": "Resume uploaded and analyzed successfully.",
        "resume": resume.to_dict(include_text=True),
        "analysis": analysis.to_dict(),
        "recommendations": [r.to_dict() for r in rec_models],
        "recommended_courses": [c.to_dict() for c in course_recs],
        "identified_roles": identified_roles,
        "bullet_rewrites": bullet_rewrites,
    }), 201


@resumes_bp.route("", methods=["GET"])
@token_required
def list_resumes():
    resumes = (
        Resume.query.filter_by(user_id=g.current_user.id)
        .order_by(Resume.uploaded_at.desc())
        .all()
    )
    items = []
    for res in resumes:
        latest_analysis = (
            ResumeAnalysis.query.filter_by(resume_id=res.id, user_id=g.current_user.id)
            .order_by(ResumeAnalysis.analyzed_at.desc())
            .first()
        )
        item = res.to_dict(include_text=False)
        item["latest_analysis"] = latest_analysis.to_dict() if latest_analysis else None
        items.append(item)

    return jsonify({"resumes": items}), 200


@resumes_bp.route("/<int:resume_id>", methods=["GET"])
@token_required
def get_resume(resume_id):
    resume = Resume.query.filter_by(id=resume_id, user_id=g.current_user.id).first()
    if not resume:
        return jsonify({"error": "Resume not found."}), 404

    latest_analysis = (
        ResumeAnalysis.query.filter_by(resume_id=resume.id, user_id=g.current_user.id)
        .order_by(ResumeAnalysis.analyzed_at.desc())
        .first()
    )
    recommendations = []
    course_recs = []
    identified_roles = []
    if latest_analysis:
        recommendations = (
            JobRecommendation.query.filter_by(analysis_id=latest_analysis.id, user_id=g.current_user.id)
            .order_by(JobRecommendation.compatibility_score.desc())
            .all()
        )
        course_recs = (
            CourseRecommendation.query.filter_by(analysis_id=latest_analysis.id, user_id=g.current_user.id)
            .order_by(CourseRecommendation.match_score.desc())
            .all()
        )
        identified_roles = identify_job_roles(
            resume.extracted_text,
            latest_analysis.to_dict().get("technical_skills", []),
            current_app.config.get("DATASETS_DIR"),
            top_n=5,
        )

    bullet_rewrites = analyze_and_rewrite_bullets(resume.extracted_text, resume.parsed_data)

    return jsonify({
        "resume": resume.to_dict(include_text=True),
        "analysis": latest_analysis.to_dict() if latest_analysis else None,
        "recommendations": [r.to_dict() for r in recommendations],
        "recommended_courses": [c.to_dict() for c in course_recs],
        "identified_roles": identified_roles,
        "bullet_rewrites": bullet_rewrites,
    }), 200


@resumes_bp.route("/analysis/<int:analysis_id>", methods=["GET"])
@token_required
def get_analysis_by_id(analysis_id):
    analysis = ResumeAnalysis.query.filter_by(id=analysis_id, user_id=g.current_user.id).first()
    if not analysis:
        return jsonify({"error": "Analysis report not found."}), 404

    resume = Resume.query.filter_by(id=analysis.resume_id, user_id=g.current_user.id).first()
    recommendations = (
        JobRecommendation.query.filter_by(analysis_id=analysis.id, user_id=g.current_user.id)
        .order_by(JobRecommendation.compatibility_score.desc())
        .all()
    )
    course_recs = (
        CourseRecommendation.query.filter_by(analysis_id=analysis.id, user_id=g.current_user.id)
        .order_by(CourseRecommendation.match_score.desc())
        .all()
    )
    identified_roles = []
    bullet_rewrites = []
    if resume:
        identified_roles = identify_job_roles(
            resume.extracted_text,
            analysis.to_dict().get("technical_skills", []),
            current_app.config.get("DATASETS_DIR"),
            top_n=5,
        )
        bullet_rewrites = analyze_and_rewrite_bullets(resume.extracted_text, resume.parsed_data)

    return jsonify({
        "resume": resume.to_dict(include_text=True) if resume else None,
        "analysis": analysis.to_dict(),
        "recommendations": [r.to_dict() for r in recommendations],
        "recommended_courses": [c.to_dict() for c in course_recs],
        "identified_roles": identified_roles,
        "bullet_rewrites": bullet_rewrites,
    }), 200


@resumes_bp.route("/analysis/<int:analysis_id>/export-pdf", methods=["GET"])
@token_required
def export_analysis_pdf(analysis_id):
    analysis = ResumeAnalysis.query.filter_by(id=analysis_id, user_id=g.current_user.id).first()
    if not analysis:
        return jsonify({"error": "Analysis report not found."}), 404

    resume = Resume.query.filter_by(id=analysis.resume_id, user_id=g.current_user.id).first()
    recommendations = (
        JobRecommendation.query.filter_by(analysis_id=analysis.id, user_id=g.current_user.id)
        .order_by(JobRecommendation.compatibility_score.desc())
        .limit(6)
        .all()
    )
    course_recs = (
        CourseRecommendation.query.filter_by(analysis_id=analysis.id, user_id=g.current_user.id)
        .order_by(CourseRecommendation.match_score.desc())
        .limit(6)
        .all()
    )
    pdf_buf = generate_analysis_pdf(
        resume,
        analysis.to_dict(),
        [r.to_dict() for r in recommendations],
        [c.to_dict() for c in course_recs],
    )
    base_name = os.path.splitext(resume.original_filename if resume else f"analysis_{analysis.id}")[0]
    return send_file(
        pdf_buf,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"ResumeIQ_Report_{base_name}.pdf",
    )


@resumes_bp.route("/compare", methods=["GET"])
@token_required
def compare_analyses():
    first_id = request.args.get("first_id", type=int)
    second_id = request.args.get("second_id", type=int)
    if not first_id or not second_id:
        return jsonify({"error": "Please select two analysis IDs (first_id and second_id) to compare."}), 400

    a1 = ResumeAnalysis.query.filter_by(id=first_id, user_id=g.current_user.id).first()
    a2 = ResumeAnalysis.query.filter_by(id=second_id, user_id=g.current_user.id).first()
    if not a1 or not a2:
        return jsonify({"error": "One or both selected analysis reports were not found."}), 404

    r1 = Resume.query.filter_by(id=a1.resume_id, user_id=g.current_user.id).first()
    r2 = Resume.query.filter_by(id=a2.resume_id, user_id=g.current_user.id).first()
    d1 = a1.to_dict()
    d2 = a2.to_dict()

    skills1 = d1["technical_skills"] + d1["soft_skills"]
    skills2 = d2["technical_skills"] + d2["soft_skills"]
    set1 = {s.lower(): s for s in skills1}
    set2 = {s.lower(): s for s in skills2}

    newly_added = [set2[k] for k in set2 if k not in set1]
    removed = [set1[k] for k in set1 if k not in set2]
    miss1 = {s.lower(): s for s in d1["missing_skills"]}
    miss2 = {s.lower() for s in d2["missing_skills"]}
    resolved_missing = [miss1[k] for k in miss1 if k not in miss2]

    categories = [
        {"label": "Overall Score", "before": d1["overall_score"], "after": d2["overall_score"], "delta": round(d2["overall_score"] - d1["overall_score"], 1)},
        {"label": "Technical Skills", "before": d1["technical_skills_score"], "after": d2["technical_skills_score"], "delta": round(d2["technical_skills_score"] - d1["technical_skills_score"], 1)},
        {"label": "Education", "before": d1["education_score"], "after": d2["education_score"], "delta": round(d2["education_score"] - d1["education_score"], 1)},
        {"label": "Projects", "before": d1["project_score"], "after": d2["project_score"], "delta": round(d2["project_score"] - d1["project_score"], 1)},
        {"label": "Experience", "before": d1["experience_score"], "after": d2["experience_score"], "delta": round(d2["experience_score"] - d1["experience_score"], 1)},
    ]

    return jsonify({
        "before": {
            "analysis_id": d1["id"],
            "filename": r1.original_filename if r1 else f"Analysis #{d1['id']}",
            "analyzed_at": d1["analyzed_at"],
            "overall_score": d1["overall_score"],
            "skills_count": len(skills1),
        },
        "after": {
            "analysis_id": d2["id"],
            "filename": r2.original_filename if r2 else f"Analysis #{d2['id']}",
            "analyzed_at": d2["analyzed_at"],
            "overall_score": d2["overall_score"],
            "skills_count": len(skills2),
        },
        "overall_delta": round(d2["overall_score"] - d1["overall_score"], 1),
        "newly_added_skills": newly_added,
        "removed_skills": removed,
        "resolved_missing_skills": resolved_missing,
        "categories": categories,
    }), 200


@resumes_bp.route("/<int:resume_id>/reanalyze", methods=["POST"])
@token_required
def reanalyze_resume(resume_id):
    resume = Resume.query.filter_by(id=resume_id, user_id=g.current_user.id).first()
    if not resume:
        return jsonify({"error": "Resume not found."}), 404

    skills_catalog = Skill.query.all()
    parsed_data = parse_resume_text(resume.extracted_text, skills_catalog)
    resume.parsed_data_json = json.dumps(parsed_data)

    analysis, rec_models = _run_analysis_pipeline(resume, parsed_data, g.current_user)
    identified_roles = identify_job_roles(
        resume.extracted_text,
        parsed_data.get("technical_skills", []) + parsed_data.get("soft_skills", []),
        current_app.config.get("DATASETS_DIR"),
        top_n=5,
    )
    course_recs = (
        CourseRecommendation.query.filter_by(analysis_id=analysis.id, user_id=g.current_user.id)
        .order_by(CourseRecommendation.match_score.desc())
        .all()
    )
    bullet_rewrites = analyze_and_rewrite_bullets(resume.extracted_text, parsed_data)
    return jsonify({
        "message": "Resume re-analyzed with current job catalog and profile.",
        "resume": resume.to_dict(include_text=True),
        "analysis": analysis.to_dict(),
        "recommendations": [r.to_dict() for r in rec_models],
        "recommended_courses": [c.to_dict() for c in course_recs],
        "identified_roles": identified_roles,
        "bullet_rewrites": bullet_rewrites,
    }), 200


@resumes_bp.route("/<int:resume_id>", methods=["DELETE"])
@token_required
def delete_resume(resume_id):
    resume = Resume.query.filter_by(id=resume_id, user_id=g.current_user.id).first()
    if not resume:
        return jsonify({"error": "Resume not found."}), 404

    file_path = os.path.join(current_app.config["UPLOAD_FOLDER"], resume.stored_filename)
    db.session.delete(resume)
    db.session.commit()

    if os.path.exists(file_path):
        try:
            os.remove(file_path)
        except OSError:
            pass

    return jsonify({"message": "Resume and associated analysis records deleted."}), 200


@resumes_bp.route("/history", methods=["GET"])
@token_required
def get_history():
    entries = (
        AnalysisHistory.query.filter_by(user_id=g.current_user.id)
        .order_by(AnalysisHistory.created_at.desc())
        .all()
    )
    return jsonify({"history": [h.to_dict() for h in entries]}), 200


@resumes_bp.route("/dashboard", methods=["GET"])
@token_required
def get_dashboard():
    user = g.current_user
    total_resumes = Resume.query.filter_by(user_id=user.id).count()
    analyses = (
        ResumeAnalysis.query.filter_by(user_id=user.id)
        .order_by(ResumeAnalysis.analyzed_at.desc())
        .all()
    )
    latest_analysis = analyses[0] if analyses else None

    recommendations = []
    recommended_courses = []
    if latest_analysis:
        recommendations = (
            JobRecommendation.query.filter_by(analysis_id=latest_analysis.id, user_id=user.id)
            .order_by(JobRecommendation.compatibility_score.desc())
            .limit(6)
            .all()
        )
        recommended_courses = (
            CourseRecommendation.query.filter_by(analysis_id=latest_analysis.id, user_id=user.id)
            .order_by(CourseRecommendation.match_score.desc())
            .limit(4)
            .all()
        )
        if not recommended_courses:
            all_courses = Course.query.all()
            fresh_courses = recommend_courses(
                missing_skills=latest_analysis.to_dict().get("missing_skills", []),
                courses=all_courses,
                target_role=user.target_role or "",
                interests=user.interests or [],
                top_n=4,
            )
            recommended_courses_payload = fresh_courses
        else:
            recommended_courses_payload = [c.to_dict() for c in recommended_courses]
    else:
        recommended_courses_payload = []

    history = (
        AnalysisHistory.query.filter_by(user_id=user.id)
        .order_by(AnalysisHistory.created_at.desc())
        .limit(8)
        .all()
    )

    score_trend = [
        {
            "date": a.analyzed_at.strftime("%b %d %H:%M") if a.analyzed_at else "",
            "overall_score": round(a.overall_score, 1),
            "skills_score": round(a.technical_skills_score, 1),
            "project_score": round(a.project_score, 1),
        }
        for a in reversed(analyses[:8])
    ]

    return jsonify({
        "user": user.to_dict(),
        "total_resumes_analyzed": len(analyses),
        "total_uploaded_resumes": total_resumes,
        "latest_analysis": latest_analysis.to_dict() if latest_analysis else None,
        "recommended_jobs": [r.to_dict() for r in recommendations],
        "recommended_courses": recommended_courses_payload,
        "recent_history": [h.to_dict() for h in history],
        "score_trend": score_trend,
    }), 200
