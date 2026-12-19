"""Skill Gap Analysis & Learning Recommendation Service."""
import json
from app.models import Course
from app.services.course_recommender import recommend_courses


def analyze_skill_gap(candidate_skills: list[str], job, skills_catalog: list) -> dict:
    """Compare candidate skills against a target job's requirements and attach learning guides."""
    candidate_norm = {s.strip().lower() for s in candidate_skills}
    catalog_map = {s.normalized_name: s for s in skills_catalog}

    required_skills = [req.skill_name for req in job.requirements]
    matched_skills = [s for s in required_skills if s.strip().lower() in candidate_norm]
    missing_skills = [s for s in required_skills if s.strip().lower() not in candidate_norm]

    total = len(required_skills)
    match_percentage = round((len(matched_skills) / total) * 100.0, 1) if total > 0 else 0.0

    learning_recommendations = []
    for req in job.requirements:
        norm = req.skill_name.strip().lower()
        if norm in candidate_norm:
            continue

        skill_obj = catalog_map.get(norm)
        resources = []
        description = f"Core competency required for {job.title} ({job.category})."
        category = "Technical"
        if skill_obj:
            category = skill_obj.category
            description = skill_obj.description or description
            try:
                resources = json.loads(skill_obj.learning_resources_json) if skill_obj.learning_resources_json else []
            except (ValueError, TypeError):
                resources = []

        if not resources:
            resources = [
                {
                    "title": f"Learn {req.skill_name} Fundamentals",
                    "platform": "freeCodeCamp / Official Docs",
                    "url": f"https://www.google.com/search?q=learn+{req.skill_name.replace(' ', '+')}",
                }
            ]

        learning_recommendations.append(
            {
                "skill": req.skill_name,
                "category": category,
                "priority": "High (Mandatory)" if req.is_mandatory else "Medium (Recommended)",
                "description": description,
                "resources": resources,
                "practice_tip": f"Build a small portfolio project or mini-case study applying {req.skill_name} to demonstrate practical proficiency.",
            }
        )

    coursera_courses = []
    if missing_skills:
        all_courses = Course.query.all()
        coursera_courses = recommend_courses(
            missing_skills=missing_skills,
            courses=all_courses,
            target_role=job.category,
            top_n=6,
        )

    return {
        "job": job.to_dict(),
        "candidate_skills": candidate_skills,
        "required_skills": required_skills,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "match_percentage": match_percentage,
        "learning_recommendations": learning_recommendations,
        "coursera_courses": coursera_courses,
    }
