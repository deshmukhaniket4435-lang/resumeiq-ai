"""Intelligent Job Recommendation & Role Identification Engine (TF-IDF + Cosine Similarity)."""
import os
import re
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.services.resume_parser import _extract_skills
from app.services.resume_analyzer import extract_top_keywords

_ROLE_MODEL_CACHE = {}

CS_DEGREE_PATTERN = re.compile(
    r"\b(b\.?\s?sc|b\.?\s?tech|b\.?\s?e|bca|m\.?\s?sc|m\.?\s?tech|mca|bachelor|master|"
    r"computer science|information technology|software|data science|engineering|statistics|mathematics)\b",
    re.IGNORECASE,
)


def _compute_education_match(parsed_data: dict, user=None, job=None) -> float:
    """Estimate education alignment (0.0 - 1.0) from parsed education and user profile."""
    edu_entries = parsed_data.get("education", []) or []
    edu_level = (getattr(user, "education_level", None) or "") if user else ""
    combined = (" ".join(edu_entries) + " " + edu_level).strip()
    if not combined:
        return 0.35

    score = 0.6
    if CS_DEGREE_PATTERN.search(combined):
        score = 0.9
        if re.search(r"\b(m\.?\s?sc|m\.?\s?tech|mca|master|ph\.?\s?d)\b", combined, re.IGNORECASE):
            score = 1.0
        elif job and any(k in job.category.lower() for k in ("data", "machine learning", "software", "developer")):
            score = 0.95
    return round(score, 4)


def _compute_experience_match(est_exp: float, job_exp_level: str) -> float:
    """Compare candidate estimated experience years against job experience level."""
    lvl = (job_exp_level or "").lower()
    if "fresher" in lvl or "0-1" in lvl or "0-2" in lvl or "entry" in lvl:
        if est_exp <= 2.5:
            return 1.0
        return 0.85
    if "1-3" in lvl or "1-2" in lvl or "junior" in lvl:
        if est_exp >= 1.0:
            return 1.0
        if est_exp >= 0.5:
            return 0.82
        return 0.65
    if "3-" in lvl or "senior" in lvl or "mid" in lvl:
        return 1.0 if est_exp >= 3.0 else (0.75 if est_exp >= 1.5 else 0.45)
    return 0.8


def recommend_jobs(
    parsed_data: dict,
    raw_text: str,
    jobs: list,
    user=None,
    top_n: int = 10,
) -> list[dict]:
    """Rank active jobs by TF-IDF cosine similarity + skill, education, experience, and interest match."""
    if not jobs:
        return []

    candidate_skills = parsed_data.get("technical_skills", []) + parsed_data.get("soft_skills", [])
    candidate_skills_norm = {s.strip().lower() for s in candidate_skills}

    interests = getattr(user, "interests", []) if user else []
    target_role = (getattr(user, "target_role", None) or "") if user else ""
    edu_level = (getattr(user, "education_level", None) or "") if user else ""
    est_exp = float(parsed_data.get("estimated_experience_years", 0.0) or 0.0)

    skill_tokens = " ".join(candidate_skills * 3)
    profile_doc = " ".join(
        [
            raw_text,
            skill_tokens,
            target_role,
            " ".join(interests),
            edu_level,
            " ".join(parsed_data.get("education", [])),
        ]
    ).strip()

    job_docs = []
    for job in jobs:
        req_skills_str = " ".join([r.skill_name for r in job.requirements] * 3)
        job_doc = f"{job.title} {job.category} {job.description} {req_skills_str}"
        job_docs.append(job_doc)

    corpus = [profile_doc] + job_docs
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=3500)
    tfidf_matrix = vectorizer.fit_transform(corpus)
    similarities = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:]).flatten()

    recommendations = []
    interests_low = {i.strip().lower() for i in interests}
    target_low = target_role.strip().lower()

    for idx, job in enumerate(jobs):
        tfidf_sim = float(similarities[idx])
        req_names = [r.skill_name for r in job.requirements]

        matching_skills = [r for r in req_names if r.strip().lower() in candidate_skills_norm]
        missing_skills = [r for r in req_names if r.strip().lower() not in candidate_skills_norm]

        total_weight = sum(r.weight for r in job.requirements) or 1.0
        matched_weight = sum(
            r.weight for r in job.requirements if r.skill_name.strip().lower() in candidate_skills_norm
        )
        skill_ratio = matched_weight / total_weight

        edu_fit = _compute_education_match(parsed_data, user=user, job=job)
        exp_fit = _compute_experience_match(est_exp, job.experience_level)

        cat_low = job.category.lower()
        title_low = job.title.lower()
        interest_score = 0.5
        if target_low and (target_low in cat_low or target_low in title_low):
            interest_score = 1.0
        elif any(intr in cat_low or intr in title_low for intr in interests_low):
            interest_score = 0.85

        raw_score = (
            (0.45 * skill_ratio)
            + (0.30 * min(tfidf_sim * 1.4, 1.0))
            + (0.10 * edu_fit)
            + (0.08 * exp_fit)
            + (0.07 * interest_score)
        )
        compatibility = round(min(max(raw_score * 100.0, 0.0), 100.0), 1)

        recommendations.append(
            {
                "job_id": job.id,
                "job": job,
                "compatibility_score": compatibility,
                "tfidf_similarity": round(tfidf_sim, 4),
                "skill_match_ratio": round(skill_ratio, 4),
                "education_match_score": edu_fit,
                "experience_match_score": exp_fit,
                "matching_skills": matching_skills,
                "missing_skills": missing_skills,
            }
        )

    recommendations.sort(
        key=lambda x: (x["compatibility_score"], len(x["matching_skills"]), x["tfidf_similarity"]),
        reverse=True,
    )
    return recommendations[:top_n]


def _load_role_corpus(datasets_dir: str):
    """Load and vectorize job_title_des.csv once for fast TF-IDF role identification."""
    if not datasets_dir:
        return None
    csv_path = os.path.join(datasets_dir, "job_title_des.csv")
    if csv_path in _ROLE_MODEL_CACHE:
        return _ROLE_MODEL_CACHE[csv_path]
    if not os.path.isfile(csv_path):
        return None

    df = pd.read_csv(csv_path, encoding="utf-8", on_bad_lines="skip")
    df = df.dropna(subset=["Job Title", "Job Description"]).copy()
    df["Job Title"] = df["Job Title"].astype(str).str.strip()
    df["Job Description"] = df["Job Description"].astype(str).str.strip()
    df = df[(df["Job Title"] != "") & (df["Job Description"] != "")].reset_index(drop=True)
    if df.empty:
        return None

    docs = (df["Job Title"] + " " + df["Job Description"]).tolist()
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=5000)
    matrix = vectorizer.fit_transform(docs)

    cached = {
        "df": df,
        "vectorizer": vectorizer,
        "matrix": matrix,
        "title_counts": df["Job Title"].value_counts().to_dict(),
    }
    _ROLE_MODEL_CACHE[csv_path] = cached
    return cached


def identify_job_roles(raw_text: str, candidate_skills: list[str], datasets_dir: str, top_n: int = 5) -> list[dict]:
    """Identify best-aligned industry job roles from job_title_des.csv using TF-IDF & Cosine Similarity."""
    model = _load_role_corpus(datasets_dir)
    if not model:
        return []

    query_text = (raw_text or "") + " " + " ".join((candidate_skills or []) * 3)
    if not query_text.strip():
        return []

    q_vec = model["vectorizer"].transform([query_text])
    sims = cosine_similarity(q_vec, model["matrix"]).flatten()

    df = model["df"]
    title_best = {}
    for idx, sim in enumerate(sims):
        title = df.at[idx, "Job Title"]
        score = float(sim)
        current = title_best.get(title)
        if current is None:
            title_best[title] = {"scores": [score], "best_score": score, "best_idx": idx}
        else:
            current["scores"].append(score)
            if score > current["best_score"]:
                current["best_score"] = score
                current["best_idx"] = idx

    results = []
    for title, info in title_best.items():
        top_scores = sorted(info["scores"], reverse=True)[:5]
        avg_top = sum(top_scores) / len(top_scores)
        blended = min(100.0, round((0.65 * info["best_score"] + 0.35 * avg_top) * 145.0, 1))
        desc = " ".join(df.at[info["best_idx"], "Job Description"].split())
        results.append(
            {
                "job_title": title,
                "similarity_score": blended,
                "raw_cosine_similarity": round(info["best_score"], 4),
                "dataset_records_count": model["title_counts"].get(title, len(info["scores"])),
                "sample_description_excerpt": (desc[:240] + "...") if len(desc) > 240 else desc,
                "source_dataset": "job_title_des.csv",
            }
        )

    results.sort(key=lambda x: x["similarity_score"], reverse=True)
    return results[:top_n]


def match_custom_jd(
    parsed_data: dict,
    raw_text: str,
    jd_text: str,
    skills_catalog: list,
) -> dict:
    """Compare a candidate resume against any custom Job Description using TF-IDF & skill/keyword matching."""
    jd_clean = (jd_text or "").strip()
    if len(jd_clean) < 15:
        raise ValueError("Please provide a Job Description with at least 15 characters.")

    jd_tech, jd_soft = _extract_skills(jd_clean, skills_catalog)
    jd_skills = list(dict.fromkeys(jd_tech + jd_soft))

    cand_tech = parsed_data.get("technical_skills", []) or []
    cand_soft = parsed_data.get("soft_skills", []) or []
    cand_skills = cand_tech + cand_soft
    cand_norm = {s.strip().lower() for s in cand_skills}

    # Also collect significant JD NLP keywords if explicit skills are few
    jd_kw_items = extract_top_keywords(jd_clean, limit=18)
    jd_keywords = [item["keyword"] for item in jd_kw_items]

    matched_skills = [s for s in jd_skills if s.lower() in cand_norm]
    missing_skills = [s for s in jd_skills if s.lower() not in cand_norm]

    raw_low = (raw_text or "").lower()
    matched_kw = []
    missing_kw = []
    for kw in jd_keywords:
        if len(kw) < 3:
            continue
        if kw in cand_norm or re.search(rf"\b{re.escape(kw)}\b", raw_low):
            matched_kw.append(kw)
        else:
            missing_kw.append(kw)

    # Combine canonical skills + top keywords cleanly for badge display
    matched_badges = list(dict.fromkeys(matched_skills + [k for k in matched_kw if k.lower() not in {s.lower() for s in matched_skills}]))[:15]
    missing_badges = list(dict.fromkeys(missing_skills + [k for k in missing_kw if k.lower() not in {s.lower() for s in missing_skills}]))[:12]

    # TF-IDF Cosine Similarity
    cand_doc = f"{raw_text or ''} {' '.join(cand_skills * 3)}".strip()
    jd_doc = f"{jd_clean} {' '.join(jd_skills * 3)}".strip()
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=3000)
    mat = vectorizer.fit_transform([cand_doc, jd_doc])
    tfidf_sim = float(cosine_similarity(mat[0:1], mat[1:2])[0][0])

    skill_ratio = (len(matched_skills) / len(jd_skills)) if jd_skills else (
        len(matched_kw) / max(len(matched_kw) + len(missing_kw), 1)
    )
    kw_ratio = len(matched_kw) / max(len(matched_kw) + len(missing_kw), 1)

    match_pct = round(
        min(max(((0.50 * skill_ratio) + (0.30 * min(tfidf_sim * 1.45, 1.0)) + (0.20 * kw_ratio)) * 100.0, 0.0), 100.0),
        1,
    )

    if match_pct >= 75:
        verdict = "Strong alignment with this custom job description."
    elif match_pct >= 50:
        verdict = "Moderate alignment — adding the missing critical keywords below can boost your fit."
    else:
        verdict = "Low initial alignment — prioritize building the missing core skills and tailoring resume keywords."

    return {
        "custom_jd_match_score": match_pct,
        "tfidf_similarity": round(tfidf_sim * 100, 1),
        "skill_match_ratio": round(skill_ratio * 100, 1),
        "keyword_match_ratio": round(kw_ratio * 100, 1),
        "jd_detected_skills": jd_skills,
        "matched_keywords": matched_badges,
        "missing_critical_keywords": missing_badges,
        "verdict": verdict,
    }

