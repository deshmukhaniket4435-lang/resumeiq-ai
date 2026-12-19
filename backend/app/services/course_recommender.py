"""Coursera Course Recommendation Service using TF-IDF & Skill Gap Overlap."""
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Map short resume skill names to broader Coursera skill phrases for better recall
SKILL_EXPANSIONS = {
    "sql": "sql database mysql postgresql query",
    "excel": "excel spreadsheet microsoft excel",
    "power bi": "power bi business intelligence data visualization dashboard",
    "python": "python programming pandas numpy",
    "machine learning": "machine learning scikit-learn predictive modeling",
    "deep learning": "deep learning neural networks tensorflow pytorch",
    "nlp": "natural language processing text mining",
    "react": "react frontend javascript web development",
    "node.js": "node.js backend javascript api",
    "flask": "flask python web api backend",
    "django": "django python web backend",
    "statistics": "statistics probability statistical analysis hypothesis testing",
    "data visualization": "data visualization charts dashboards tableau power bi",
    "docker": "docker containers devops cloud",
    "aws": "aws cloud computing",
    "dax": "power bi dax data analysis business intelligence",
    "power query": "power bi etl data transformation excel",
    "tableau": "tableau data visualization business intelligence",
    "etl": "etl data engineering data pipelines",
    "git": "git github version control",
}


def _expand_terms(skills: list[str]) -> str:
    tokens = []
    for s in skills:
        low = s.strip().lower()
        if not low:
            continue
        tokens.append(low)
        if low in SKILL_EXPANSIONS:
            tokens.append(SKILL_EXPANSIONS[low])
    return " ".join(tokens)


def recommend_courses(
    missing_skills: list[str],
    courses: list,
    target_role: str = "",
    interests: list[str] | None = None,
    level_filter: str | None = None,
    search_query: str = "",
    top_n: int = 12,
) -> list[dict]:
    """Rank Coursera courses based on missing skills, target job role, and candidate interests."""
    if not courses:
        return []

    filtered = courses
    if level_filter and level_filter.lower() != "all":
        lf = level_filter.strip().lower()
        filtered = [c for c in filtered if (c.difficulty or "").strip().lower() == lf]

    if search_query and search_query.strip():
        sq = search_query.strip().lower()
        filtered = [
            c
            for c in filtered
            if sq in c.title.lower()
            or sq in c.organization.lower()
            or sq in c.skills_text.lower()
            or (c.description and sq in c.description.lower())
        ]

    if not filtered:
        return []

    clean_missing = [s.strip() for s in (missing_skills or []) if s and s.strip()]
    interests = [i.strip() for i in (interests or []) if i and i.strip()]
    target_role = (target_role or "").strip()

    # Build query document prioritizing missing skills, then target role & interests
    query_parts = []
    if clean_missing:
        expanded = _expand_terms(clean_missing)
        query_parts.append(" ".join(clean_missing * 3))
        query_parts.append(expanded)
    if target_role:
        query_parts.append(f"{target_role} {target_role}")
    if interests:
        query_parts.append(" ".join(interests))

    query_doc = " ".join(query_parts).strip()
    if not query_doc:
        # Neutral browse order sorted by rating when no missing skills or profile provided
        sorted_courses = sorted(
            filtered,
            key=lambda c: (c.rating or 0.0, c.title.lower()),
            reverse=True,
        )[:top_n]
        return [
            {
                "course": c.to_dict(),
                "course_id": c.id,
                "match_score": round((c.rating or 4.0) * 18.0, 1),
                "matched_missing_skills": [],
                "reason": "Popular Coursera program matching general Computer Science tracks.",
            }
            for c in sorted_courses
        ]

    course_docs = [
        f"{c.title} {c.title} {c.skills_text} {c.skills_text} {c.organization} {c.description or ''}"
        for c in filtered
    ]

    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=4000)
    matrix = vectorizer.fit_transform([query_doc] + course_docs)
    sims = cosine_similarity(matrix[0:1], matrix[1:]).flatten()

    results = []
    for idx, course in enumerate(filtered):
        sim = float(sims[idx])
        course_skills_low = [cs.lower() for cs in course.skills_list]
        course_blob = f"{course.title} {course.skills_text}".lower()

        matched_missing = []
        for ms in clean_missing:
            ms_low = ms.lower()
            if any(ms_low in cs or cs in ms_low for cs in course_skills_low) or ms_low in course_blob:
                matched_missing.append(ms)

        missing_coverage = (len(matched_missing) / len(clean_missing)) if clean_missing else 0.0
        rating_norm = ((course.rating or 4.0) / 5.0)

        role_bonus = 0.0
        if target_role and any(w in course_blob for w in target_role.lower().split() if len(w) > 2):
            role_bonus = 1.0

        raw_score = (0.48 * missing_coverage) + (0.37 * min(sim * 1.8, 1.0)) + (0.08 * role_bonus) + (0.07 * rating_norm)
        match_score = round(min(max(raw_score * 100.0, 0.0), 100.0), 1)

        if matched_missing:
            reason = f"Directly covers missing skill(s): {', '.join(matched_missing[:4])}."
        elif target_role and role_bonus > 0:
            reason = f"Aligns with your target role ({target_role})."
        else:
            reason = "Strong semantic match with your career interests and skill profile."

        results.append(
            {
                "course": course.to_dict(),
                "course_id": course.id,
                "match_score": match_score,
                "tfidf_similarity": round(sim * 100, 1),
                "matched_missing_skills": matched_missing,
                "reason": reason,
            }
        )

    results.sort(
        key=lambda x: (
            len(x["matched_missing_skills"]),
            x["match_score"],
            x["course"].get("rating") or 0.0,
        ),
        reverse=True,
    )
    return results[:top_n]
