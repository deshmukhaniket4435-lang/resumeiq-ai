"""College Placement Cell / TPO Bulk Resume Ranking Service."""
import os
import tempfile
from werkzeug.utils import secure_filename

from app.services.job_recommender import match_custom_jd, recommend_jobs
from app.services.resume_analyzer import analyze_resume
from app.services.resume_parser import extract_text_from_file, parse_resume_text
from app.utils.file_security import allowed_extension, DOCX_MAGIC, PDF_MAGIC

DEFAULT_LOCAL_RESUMES_DIR = r"D:\Field Project 2\Resumes"


def _process_single_file(filepath: str, original_name: str, file_type: str, skills_catalog: list, target_job=None, custom_jd: str = "") -> dict:
    raw_text = extract_text_from_file(filepath, file_type)
    parsed = parse_resume_text(raw_text, skills_catalog)
    analysis = analyze_resume(parsed, raw_text, jobs=[target_job] if target_job else None)

    all_skills = analysis["technical_skills"] + analysis["soft_skills"]

    if custom_jd and len(custom_jd.strip()) >= 15:
        jd_match = match_custom_jd(parsed, raw_text, custom_jd, skills_catalog)
        match_pct = jd_match["custom_jd_match_score"]
        matched_skills = jd_match["matched_keywords"]
        missing_skills = jd_match["missing_critical_keywords"]
    elif target_job is not None:
        recs = recommend_jobs(parsed, raw_text, [target_job], top_n=1)
        rec = recs[0] if recs else {}
        match_pct = rec.get("compatibility_score", 0.0)
        matched_skills = rec.get("matching_skills", [])
        missing_skills = rec.get("missing_skills", [])
    else:
        match_pct = analysis["overall_score"]
        matched_skills = analysis["technical_skills"][:6]
        missing_skills = analysis["missing_skills"][:6]

    candidate_name = parsed.get("full_name") or os.path.splitext(original_name)[0].replace("_", " ")
    return {
        "filename": original_name,
        "candidate_name": candidate_name,
        "email": parsed.get("email") or "Not detected",
        "ats_score": analysis["overall_score"],
        "match_percentage": match_pct,
        "key_skills": all_skills[:10],
        "skills_count": len(all_skills),
        "matched_skills": matched_skills[:8],
        "missing_skills": missing_skills[:6],
        "experience_years": parsed.get("estimated_experience_years", 0.0),
        "education_summary": (parsed.get("education") or ["Not specified"])[0][:120],
    }


def rank_uploaded_resumes(
    file_storages: list,
    skills_catalog: list,
    max_bytes: int,
    target_job=None,
    custom_jd: str = "",
) -> dict:
    """Validate, parse, score, and rank multiple uploaded PDF/DOCX resumes."""
    candidates = []
    skipped = []

    with tempfile.TemporaryDirectory(prefix="tpo_bulk_") as tmpdir:
        for fs in file_storages:
            if not fs or not fs.filename:
                continue
            name = secure_filename(fs.filename)
            ext = allowed_extension(name)
            if not ext:
                skipped.append({"filename": fs.filename, "reason": "Unsupported extension (only PDF/DOCX allowed)."})
                continue

            raw_bytes = fs.read()
            if not raw_bytes or len(raw_bytes) > max_bytes:
                skipped.append({"filename": name, "reason": "Empty file or exceeds size limit."})
                continue

            if ext == "pdf" and not raw_bytes.lstrip().startswith(PDF_MAGIC):
                skipped.append({"filename": name, "reason": "Invalid PDF signature."})
                continue
            if ext == "docx" and not raw_bytes.startswith(DOCX_MAGIC):
                skipped.append({"filename": name, "reason": "Invalid DOCX signature."})
                continue

            tmp_path = os.path.join(tmpdir, name)
            with open(tmp_path, "wb") as out:
                out.write(raw_bytes)

            try:
                candidates.append(_process_single_file(tmp_path, name, ext, skills_catalog, target_job, custom_jd))
            except Exception as exc:
                skipped.append({"filename": name, "reason": str(exc)})

    candidates.sort(key=lambda c: (c["match_percentage"], c["ats_score"], c["skills_count"]), reverse=True)
    for idx, cand in enumerate(candidates, start=1):
        cand["rank"] = idx

    return {
        "candidates": candidates,
        "total_processed": len(candidates),
        "skipped_files": skipped,
    }


def rank_local_resumes_folder(
    folder_path: str,
    skills_catalog: list,
    limit: int = 25,
    target_job=None,
    custom_jd: str = "",
) -> dict:
    """Scan local resumes folder (e.g., D:\\Field Project 2\\Resumes) and rank valid PDF/DOCX resumes."""
    if not folder_path or not os.path.isdir(folder_path):
        raise FileNotFoundError(f"Resumes directory not found: {folder_path}")

    files = sorted(
        f
        for f in os.listdir(folder_path)
        if not f.startswith("~$") and f.lower().endswith((".pdf", ".docx"))
    )
    selected = files[: max(1, min(int(limit), 250))]

    candidates = []
    skipped = []
    for fname in selected:
        fpath = os.path.join(folder_path, fname)
        ext = fname.rsplit(".", 1)[-1].lower()
        try:
            candidates.append(_process_single_file(fpath, fname, ext, skills_catalog, target_job, custom_jd))
        except Exception as exc:
            skipped.append({"filename": fname, "reason": str(exc)})

    candidates.sort(key=lambda c: (c["match_percentage"], c["ats_score"], c["skills_count"]), reverse=True)
    for idx, cand in enumerate(candidates, start=1):
        cand["rank"] = idx

    return {
        "candidates": candidates,
        "total_processed": len(candidates),
        "total_available_in_folder": len(files),
        "folder_scanned": folder_path,
        "skipped_files": skipped,
    }
