"""AI/NLP Resume Analysis & Scoring Engine."""
import re
from collections import Counter
import nltk
from nltk.tokenize import RegexpTokenizer

FALLBACK_STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from", "has", "have",
    "in", "is", "it", "its", "of", "on", "or", "that", "the", "to", "was", "were",
    "will", "with", "this", "using", "used", "into", "over", "under", "within",
    "across", "through", "between", "about", "during", "per", "also", "such", "their",
    "our", "my", "your", "i", "we", "they", "you", "he", "she", "resume", "cv",
}

ACTION_VERBS = {
    "developed", "built", "designed", "implemented", "created", "analyzed", "engineered",
    "optimized", "automated", "deployed", "managed", "led", "improved", "reduced",
    "increased", "integrated", "architected", "tested", "validated", "trained", "evaluated",
    "collaborated", "presented", "researched", "maintained", "delivered", "streamlined",
}


def _get_stopwords() -> set[str]:
    try:
        from nltk.corpus import stopwords
        return set(stopwords.words("english")) | FALLBACK_STOPWORDS
    except LookupError:
        return FALLBACK_STOPWORDS


def extract_top_keywords(text: str, limit: int = 15) -> list[dict]:
    """Extract top domain-relevant keywords using NLTK tokenization and stopword filtering."""
    tokenizer = RegexpTokenizer(r"[A-Za-z][A-Za-z0-9+#.\-]{1,}")
    tokens = tokenizer.tokenize(text.lower())
    stop_words = _get_stopwords()

    filtered = [
        tok.strip(".-")
        for tok in tokens
        if tok.strip(".-") not in stop_words and len(tok.strip(".-")) >= 2
    ]
    counts = Counter(filtered)
    return [{"keyword": word, "count": count} for word, count in counts.most_common(limit)]


def analyze_resume(parsed_data: dict, raw_text: str, user=None, jobs=None) -> dict:
    """Compute estimated resume scores, strengths, weaknesses, missing skills, and suggestions."""
    tech_skills = parsed_data.get("technical_skills", [])
    soft_skills = parsed_data.get("soft_skills", [])
    education = parsed_data.get("education", [])
    projects = parsed_data.get("projects", [])
    experience = parsed_data.get("work_experience", [])
    certifications = parsed_data.get("certifications", [])
    links = parsed_data.get("links", [])

    low_text = raw_text.lower()
    word_count = len(re.findall(r"\b\w+\b", raw_text))
    action_verbs_found = sorted({v for v in ACTION_VERBS if re.search(rf"\b{v}\b", low_text)})
    metrics_found = re.findall(r"\b\d+(?:\.\d+)?%|\b\d+\+?\s*(?:users|projects|datasets|models|records|clients|hours)\b", low_text)

    # 1. Technical Skills Score (0-100)
    # 10+ relevant technical skills reaches high coverage, balanced with action verbs
    skill_count = len(tech_skills)
    tech_score = min(100.0, round((min(skill_count, 12) / 12.0) * 85.0 + min(len(soft_skills), 3) * 5.0, 1))

    # 2. Education Score (0-100)
    edu_text = " ".join(education).lower()
    edu_score = 20.0 if education else 0.0
    if re.search(r"\b(b\.?sc|b\.?tech|b\.?e|bca|m\.?sc|m\.?tech|mca|bachelor|master|computer science|information technology|data science)\b", edu_text):
        edu_score += 50.0
    elif education:
        edu_score += 30.0
    if re.search(r"\b(19|20)\d{2}\b", edu_text):
        edu_score += 15.0
    if re.search(r"\b(cgpa|gpa|%|percentage|first class|distinction|\d\.\d{1,2})\b", edu_text):
        edu_score += 15.0
    edu_score = min(100.0, round(edu_score, 1))

    # 3. Project Score (0-100)
    proj_count = len(projects)
    if proj_count == 0:
        proj_score = 0.0
    else:
        base_proj = min(proj_count, 3) * 24.0  # up to 72 for 3+ projects
        proj_text = " ".join(projects).lower()
        tech_mentions_in_proj = sum(1 for s in tech_skills if s.lower() in proj_text)
        depth_bonus = min(tech_mentions_in_proj * 4.0, 18.0)
        impact_bonus = 10.0 if (metrics_found or len(action_verbs_found) >= 3) else 4.0
        proj_score = min(100.0, round(base_proj + depth_bonus + impact_bonus, 1))

    # 4. Experience Score (0-100)
    exp_count = len(experience)
    est_years = parsed_data.get("estimated_experience_years", 0.0)
    if exp_count == 0 and est_years == 0:
        exp_score = 15.0 if proj_count >= 2 else 5.0  # Fresher baseline without fabricating experience
    else:
        exp_score = min(
            100.0,
            round(
                35.0
                + min(exp_count, 3) * 12.0
                + min(est_years, 3.0) * 8.0
                + min(len(action_verbs_found), 5) * 3.0,
                1,
            ),
        )

    # Composite Overall Score (0-100)
    base_overall = (
        0.35 * tech_score
        + 0.20 * edu_score
        + 0.25 * proj_score
        + 0.20 * exp_score
    )
    bonus = 0.0
    if certifications:
        bonus += min(len(certifications) * 2.0, 4.0)
    if parsed_data.get("email") and parsed_data.get("phone"):
        bonus += 2.0
    if links:
        bonus += 2.0
    if metrics_found:
        bonus += 2.0

    overall_score = min(100.0, round(base_overall + bonus, 1))

    # Determine Missing Skills based on target role or relevant sample jobs
    missing_skills = _compute_missing_skills(tech_skills + soft_skills, user, jobs)

    # Strengths
    strengths = []
    if skill_count >= 6:
        strengths.append(f"Strong technical skill breadth with {skill_count} identified skills ({', '.join(tech_skills[:6])}).")
    elif skill_count >= 3:
        strengths.append(f"Good foundational technical skills detected: {', '.join(tech_skills)}.")
    if edu_score >= 70:
        strengths.append("Well-structured education details including degree and academic credentials.")
    if proj_count >= 2:
        strengths.append(f"Demonstrates practical application with {proj_count} documented project entries.")
    if experience:
        strengths.append("Includes hands-on work or internship experience.")
    if certifications:
        strengths.append(f"Verified {len(certifications)} certification/training item(s) strengthening domain credibility.")
    if len(action_verbs_found) >= 4:
        strengths.append(f"Effective use of technical action verbs ({', '.join(action_verbs_found[:5])}).")
    if metrics_found:
        strengths.append("Includes quantifiable metrics or measurable outcomes.")
    if not strengths:
        strengths.append("Resume document parsed successfully and ready for structured enhancement.")

    # Weaknesses
    weaknesses = []
    if skill_count < 5:
        weaknesses.append("Limited number of recognized technical skills; expand your Skills section with concrete tools and frameworks.")
    if not soft_skills:
        weaknesses.append("No explicit soft skills (e.g., Communication, Teamwork, Problem Solving) detected.")
    if proj_count == 0:
        weaknesses.append("No dedicated Projects section detected; academic or personal projects significantly boost student resumes.")
    elif proj_count == 1:
        weaknesses.append("Only 1 project detected; adding 2-3 well-documented projects improves technical evaluation.")
    if not experience:
        weaknesses.append("No formal work experience or internship entries detected.")
    if not certifications:
        weaknesses.append("No certifications listed; adding verified coursework or cloud/data certificates helps stand out.")
    if not metrics_found:
        weaknesses.append("Lacks measurable outcomes (percentages, user counts, latency/accuracy gains) in bullet points.")
    if not links:
        weaknesses.append("No GitHub, LinkedIn, or portfolio links found.")
    if word_count < 140:
        weaknesses.append("Resume content appears brief; consider elaborating on project architectures and responsibilities.")

    # Personalized Improvement Suggestions
    suggestions = []
    if missing_skills:
        suggestions.append(
            f"Prioritize learning high-demand missing skills for your target track: {', '.join(missing_skills[:5])}."
        )
    if not metrics_found:
        suggestions.append(
            "Quantify your impact using numbers (e.g., 'Improved SQL query speed by 30%' or 'Analyzed 15,000+ records in Pandas')."
        )
    if proj_count < 2:
        suggestions.append(
            "Add at least 2 end-to-end projects under a 'Projects' heading mentioning tools used, architecture, and outcomes."
        )
    if not links:
        suggestions.append(
            "Include active GitHub and LinkedIn profile URLs in your header so recruiters can verify your code and projects."
        )
    if not soft_skills:
        suggestions.append(
            "Highlight collaboration and communication skills naturally within project descriptions and a concise Skills summary."
        )
    if not certifications:
        suggestions.append(
            "Add relevant certifications (e.g., SQL, Python, AWS Cloud Practitioner, Power BI, or Machine Learning) under a 'Certifications' section."
        )
    if not parsed_data.get("summary"):
        suggestions.append(
            "Add a 2-3 line Career Objective / Professional Summary tailored to your target role at the top of the resume."
        )

    keywords = extract_top_keywords(raw_text, limit=15)

    return {
        "overall_score": overall_score,
        "technical_skills_score": tech_score,
        "education_score": edu_score,
        "project_score": proj_score,
        "experience_score": exp_score,
        "technical_skills": tech_skills,
        "soft_skills": soft_skills,
        "missing_skills": missing_skills,
        "strengths": strengths,
        "weaknesses": weaknesses,
        "suggestions": suggestions,
        "keywords": keywords,
        "section_metrics": {
            "word_count": word_count,
            "technical_skills_count": skill_count,
            "soft_skills_count": len(soft_skills),
            "projects_count": proj_count,
            "experience_count": exp_count,
            "certifications_count": len(certifications),
            "action_verbs_count": len(action_verbs_found),
            "metrics_mentions": len(metrics_found),
        },
        "score_disclaimer": (
            "Estimated AI evaluation for career guidance and academic demonstration only — "
            "not an official hiring or employer ATS score."
        ),
    }


def _compute_missing_skills(candidate_skills: list[str], user=None, jobs=None) -> list[str]:
    """Identify missing high-frequency skills relevant to user's target role or best matching jobs."""
    candidate_norm = {s.strip().lower() for s in candidate_skills}
    if not jobs:
        core_baseline = ["Python", "SQL", "Git", "HTML", "CSS", "JavaScript", "Communication", "Teamwork"]
        return [s for s in core_baseline if s.lower() not in candidate_norm]

    target_role = (getattr(user, "target_role", None) or "").strip().lower()
    interests = [i.strip().lower() for i in (getattr(user, "interests", None) or [])]

    relevant_jobs = []
    if target_role or interests:
        for job in jobs:
            cat = job.category.lower()
            title = job.title.lower()
            if (target_role and (target_role in cat or target_role in title)) or any(
                intr in cat or intr in title for intr in interests
            ):
                relevant_jobs.append(job)

    # If no explicit target role/interests matched, pick jobs with highest skill overlap
    if not relevant_jobs:
        scored = []
        for job in jobs:
            req_names = [r.skill_name for r in job.requirements]
            overlap = sum(1 for r in req_names if r.lower() in candidate_norm)
            scored.append((overlap, job))
        scored.sort(key=lambda x: x[0], reverse=True)
        relevant_jobs = [j for _, j in scored[:5]] or list(jobs[:5])

    freq = Counter()
    display_map = {}
    for job in relevant_jobs:
        for req in job.requirements:
            norm = req.skill_name.strip().lower()
            if norm not in candidate_norm:
                freq[norm] += 1
                display_map[norm] = req.skill_name

    return [display_map[norm] for norm, _ in freq.most_common(8)]
