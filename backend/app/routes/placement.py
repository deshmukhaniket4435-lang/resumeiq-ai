"""Placement Analytics & Expected Salary Predictor REST API routes."""
import re
from flask import Blueprint, current_app, g, jsonify, request
from app.models import Resume, ResumeAnalysis
from app.services.placement_analytics import get_placement_analytics, predict_expected_salary
from app.utils.auth_decorators import token_required

placement_bp = Blueprint("placement", __name__, url_prefix="/api/placement")


def _extract_predictor_defaults(user) -> dict:
    """Auto-fill salary predictor defaults from user's latest analyzed resume if available."""
    defaults = {
        "cgpa": 7.8,
        "technical_skills_count": 6,
        "projects_count": 2,
        "internships_count": 1 if (user.experience_years or 0) >= 0.3 else 0,
        "target_role": user.target_role or "Data Analyst",
        "auto_filled_from_resume": None,
    }
    latest_analysis = (
        ResumeAnalysis.query.filter_by(user_id=user.id)
        .order_by(ResumeAnalysis.analyzed_at.desc())
        .first()
    )
    if not latest_analysis:
        return defaults

    resume = Resume.query.filter_by(id=latest_analysis.resume_id, user_id=user.id).first()
    analysis_dict = latest_analysis.to_dict()
    defaults["technical_skills_count"] = len(analysis_dict.get("technical_skills", []))
    if resume:
        parsed = resume.parsed_data
        defaults["projects_count"] = len(parsed.get("projects", []))
        exp_items = parsed.get("work_experience", [])
        defaults["internships_count"] = min(len(exp_items), 4) if exp_items else defaults["internships_count"]
        defaults["auto_filled_from_resume"] = resume.original_filename

        # Extract CGPA if explicitly mentioned in education section
        edu_text = " ".join(parsed.get("education", []))
        cgpa_match = re.search(r"\b(?:cgpa|gpa)\s*[:\-]?\s*(\d(?:\.\d{1,2})?)\b", edu_text, re.IGNORECASE)
        if cgpa_match:
            try:
                val = float(cgpa_match.group(1))
                if 4.0 <= val <= 10.0:
                    defaults["cgpa"] = val
            except ValueError:
                pass
    return defaults


@placement_bp.route("/analytics", methods=["GET"])
@token_required
def placement_analytics():
    branch = (request.args.get("branch") or "").strip() or None
    college_tier = (request.args.get("college_tier") or "").strip() or None
    company_type = (request.args.get("company_type") or "").strip() or None

    try:
        payload = get_placement_analytics(
            current_app.config.get("DATASETS_DIR"),
            branch=branch,
            college_tier=college_tier,
            company_type=company_type,
        )
        payload["predictor_defaults"] = _extract_predictor_defaults(g.current_user)
        return jsonify(payload), 200
    except FileNotFoundError as exc:
        return jsonify({"error": str(exc)}), 404
    except Exception as exc:
        return jsonify({"error": f"Failed to compute placement analytics: {str(exc)}"}), 500


@placement_bp.route("/predict-salary", methods=["POST"])
@token_required
def predict_salary():
    data = request.get_json(silent=True) or {}
    try:
        cgpa = float(data.get("cgpa", 7.8))
        tech_count = int(data.get("technical_skills_count", 6))
        projects_count = int(data.get("projects_count", 2))
        internships_count = int(data.get("internships_count", 1))
        target_role = (data.get("target_role") or g.current_user.target_role or "Data Analyst").strip()
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid numeric input for salary prediction."}), 400

    try:
        prediction = predict_expected_salary(
            current_app.config.get("DATASETS_DIR"),
            cgpa=cgpa,
            technical_skills_count=tech_count,
            projects_count=projects_count,
            internships_count=internships_count,
            target_role=target_role,
        )
        return jsonify(prediction), 200
    except Exception as exc:
        return jsonify({"error": f"Failed to predict expected salary: {str(exc)}"}), 500
