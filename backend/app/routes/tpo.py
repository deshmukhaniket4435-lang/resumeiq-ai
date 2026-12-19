"""College Placement Cell / TPO Bulk Resume Ranking REST API routes."""
import os
from flask import Blueprint, current_app, jsonify, request
from app.extensions import db
from app.models import Job, Skill
from app.services.tpo_service import rank_local_resumes_folder, rank_uploaded_resumes
from app.utils.auth_decorators import token_required

tpo_bp = Blueprint("tpo", __name__, url_prefix="/api/tpo")


@tpo_bp.route("/folder-info", methods=["GET"])
@token_required
def folder_info():
    folder = current_app.config.get("LOCAL_RESUMES_DIR", r"D:\Field Project 2\Resumes")
    if not folder or not os.path.isdir(folder):
        return jsonify({"available": False, "folder": folder, "count": 0}), 200
    files = [
        f for f in os.listdir(folder)
        if not f.startswith("~$") and f.lower().endswith((".pdf", ".docx"))
    ]
    return jsonify({
        "available": True,
        "folder": folder,
        "count": len(files),
    }), 200


@tpo_bp.route("/rank", methods=["POST"])
@token_required
def rank_candidates():
    skills_catalog = Skill.query.all()
    job_id = request.form.get("job_id") or (request.get_json(silent=True) or {}).get("job_id")
    custom_jd = (request.form.get("custom_jd") or (request.get_json(silent=True) or {}).get("custom_jd") or "").strip()
    scan_local = (
        str(request.form.get("scan_local", "")).lower() == "true"
        or bool((request.get_json(silent=True) or {}).get("scan_local"))
    )
    limit = request.form.get("limit") or (request.get_json(silent=True) or {}).get("limit") or 25

    target_job = None
    if job_id:
        try:
            target_job = db.session.get(Job, int(job_id))
        except (ValueError, TypeError):
            target_job = None

    if scan_local:
        folder = current_app.config.get("LOCAL_RESUMES_DIR", r"D:\Field Project 2\Resumes")
        try:
            result = rank_local_resumes_folder(
                folder_path=folder,
                skills_catalog=skills_catalog,
                limit=int(limit),
                target_job=target_job,
                custom_jd=custom_jd,
            )
            result["mode"] = "local_folder"
            result["target_label"] = "Custom JD" if len(custom_jd) >= 15 else (target_job.title if target_job else "General ATS Score")
            return jsonify(result), 200
        except FileNotFoundError as exc:
            return jsonify({"error": str(exc)}), 404
        except Exception as exc:
            return jsonify({"error": f"Failed to scan local resumes folder: {str(exc)}"}), 500

    uploaded_files = request.files.getlist("files")
    if not uploaded_files:
        return jsonify({"error": "Please upload one or more PDF/DOCX resumes, or select 'Scan Resumes Folder'."}), 400

    max_bytes = current_app.config.get("MAX_CONTENT_LENGTH", 5 * 1024 * 1024)
    result = rank_uploaded_resumes(
        file_storages=uploaded_files,
        skills_catalog=skills_catalog,
        max_bytes=max_bytes,
        target_job=target_job,
        custom_jd=custom_jd,
    )
    result["mode"] = "multi_upload"
    result["target_label"] = "Custom JD" if len(custom_jd) >= 15 else (target_job.title if target_job else "General ATS Score")
    return jsonify(result), 200
