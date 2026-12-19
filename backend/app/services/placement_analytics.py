"""Placement Analytics & Expected Salary Predictor Service using student_placement_salary_elite_v2.csv."""
import os
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

_PLACEMENT_DF_CACHE = {}
_SALARY_MODEL_CACHE = {}

ROLE_MAP_TO_DATASET = {
    "data analyst": "Analyst",
    "business analyst": "Analyst",
    "power bi developer": "Analyst",
    "sql developer": "Analyst",
    "analyst": "Analyst",
    "data scientist": "Data Scientist",
    "machine learning engineer": "Data Scientist",
    "web developer": "Web Developer",
    "full stack developer": "Web Developer",
    "software developer": "Software Engineer",
    "software engineer": "Software Engineer",
    "python developer": "Software Engineer",
}


def _load_placement_df(datasets_dir: str) -> pd.DataFrame:
    if not datasets_dir:
        raise FileNotFoundError("DATASETS_DIR is not configured.")
    csv_path = os.path.join(datasets_dir, "student_placement_salary_elite_v2.csv")
    if csv_path in _PLACEMENT_DF_CACHE:
        return _PLACEMENT_DF_CACHE[csv_path]
    if not os.path.isfile(csv_path):
        raise FileNotFoundError("Placement dataset student_placement_salary_elite_v2.csv not found.")

    df = pd.read_csv(csv_path)
    _PLACEMENT_DF_CACHE[csv_path] = df
    return df


def get_placement_analytics(
    datasets_dir: str,
    branch: str | None = None,
    college_tier: str | None = None,
    company_type: str | None = None,
) -> dict:
    """Compute aggregate placement and salary analytics strictly from available CSV columns."""
    df_all = _load_placement_df(datasets_dir)

    filter_options = {
        "branches": sorted(df_all["branch"].dropna().astype(str).unique().tolist()),
        "college_tiers": sorted(df_all["college_tier"].dropna().astype(int).unique().tolist()),
        "company_types": sorted(
            [c for c in df_all["company_type"].dropna().astype(str).unique().tolist() if c.lower() != "none"]
        ),
    }

    df = df_all.copy()
    if branch and branch.lower() != "all":
        df = df[df["branch"].astype(str).str.lower() == branch.strip().lower()]
    if college_tier and str(college_tier).lower() != "all":
        try:
            tier_val = int(college_tier)
            df = df[df["college_tier"].astype(int) == tier_val]
        except ValueError:
            pass
    if company_type and company_type.lower() != "all":
        df = df[df["company_type"].astype(str).str.lower() == company_type.strip().lower()]

    total_students = int(len(df))
    if total_students == 0:
        return {
            "dataset_name": "student_placement_salary_elite_v2.csv",
            "total_dataset_rows": int(len(df_all)),
            "filters": filter_options,
            "summary": {
                "total_students": 0,
                "placed_count": 0,
                "unplaced_count": 0,
                "placement_rate": 0.0,
                "avg_salary_lpa": 0.0,
                "median_salary_lpa": 0.0,
                "max_salary_lpa": 0.0,
                "min_salary_lpa": 0.0,
                "avg_cgpa_placed": 0.0,
                "avg_cgpa_unplaced": 0.0,
                "avg_resume_score_placed": 0.0,
                "avg_resume_score_unplaced": 0.0,
            },
            "placement_by_branch": [],
            "placement_by_tier": [],
            "salary_by_role": [],
            "salary_by_company_type": [],
            "salary_distribution": [],
            "skills_vs_salary": [],
            "skill_count_vs_salary": [],
            "internships_impact": [],
            "backlogs_impact": [],
        }

    placed_df = df[df["placed"] == 1]
    unplaced_df = df[df["placed"] == 0]
    placed_count = int(len(placed_df))
    unplaced_count = int(len(unplaced_df))
    placement_rate = round((placed_count / total_students) * 100.0, 1)

    placed_salaries = placed_df["salary_lpa"].dropna()
    avg_salary = round(float(placed_salaries.mean()), 2) if len(placed_salaries) > 0 else 0.0
    median_salary = round(float(placed_salaries.median()), 2) if len(placed_salaries) > 0 else 0.0
    max_salary = round(float(placed_salaries.max()), 2) if len(placed_salaries) > 0 else 0.0
    min_salary = round(float(placed_salaries.min()), 2) if len(placed_salaries) > 0 else 0.0

    # Placement & Avg Salary by Branch
    branch_rows = []
    for br, grp in df.groupby("branch"):
        p_grp = grp[grp["placed"] == 1]
        tot = int(len(grp))
        plc = int(len(p_grp))
        branch_rows.append(
            {
                "branch": str(br),
                "total": tot,
                "placed": plc,
                "placement_rate": round((plc / tot) * 100.0, 1) if tot else 0.0,
                "avg_salary_lpa": round(float(p_grp["salary_lpa"].mean()), 2) if plc else 0.0,
            }
        )
    branch_rows.sort(key=lambda x: x["placement_rate"], reverse=True)

    # Placement & Avg Salary by College Tier
    tier_rows = []
    for tier, grp in df.groupby("college_tier"):
        p_grp = grp[grp["placed"] == 1]
        tot = int(len(grp))
        plc = int(len(p_grp))
        tier_rows.append(
            {
                "tier": f"Tier {int(tier)}",
                "tier_num": int(tier),
                "total": tot,
                "placed": plc,
                "placement_rate": round((plc / tot) * 100.0, 1) if tot else 0.0,
                "avg_salary_lpa": round(float(p_grp["salary_lpa"].mean()), 2) if plc else 0.0,
            }
        )
    tier_rows.sort(key=lambda x: x["tier_num"])

    # Salary by Job Role (among placed students with a valid job_role)
    role_rows = []
    valid_roles = placed_df[placed_df["job_role"].astype(str).str.lower() != "none"]
    for role, grp in valid_roles.groupby("job_role"):
        role_rows.append(
            {
                "job_role": str(role),
                "count": int(len(grp)),
                "avg_salary_lpa": round(float(grp["salary_lpa"].mean()), 2),
                "max_salary_lpa": round(float(grp["salary_lpa"].max()), 2),
            }
        )
    role_rows.sort(key=lambda x: x["avg_salary_lpa"], reverse=True)

    # Salary by Company Type
    company_rows = []
    valid_comp = placed_df[placed_df["company_type"].astype(str).str.lower() != "none"]
    for ctype, grp in valid_comp.groupby("company_type"):
        company_rows.append(
            {
                "company_type": str(ctype),
                "count": int(len(grp)),
                "avg_salary_lpa": round(float(grp["salary_lpa"].mean()), 2),
                "max_salary_lpa": round(float(grp["salary_lpa"].max()), 2),
            }
        )
    company_rows.sort(key=lambda x: x["avg_salary_lpa"], reverse=True)

    # Salary Distribution Histogram (for placed students)
    buckets = [
        ("< 45 LPA", 0, 45),
        ("45-60 LPA", 45, 60),
        ("60-75 LPA", 60, 75),
        ("75-90 LPA", 75, 90),
        ("90-105 LPA", 90, 105),
        ("105+ LPA", 105, 1000),
    ]
    salary_dist = []
    for label, lo, hi in buckets:
        cnt = int(((placed_salaries >= lo) & (placed_salaries < hi)).sum())
        salary_dist.append({"range": label, "students": cnt})

    # Individual Skills vs Salary & Placement Rate
    skill_cols = [
        ("python_skill", "Python"),
        ("dsa_skill", "DSA"),
        ("ml_skill", "Machine Learning"),
        ("web_dev_skill", "Web Development"),
    ]
    skills_vs_salary = []
    for col, label in skill_cols:
        has_s = df[df[col] == 1]
        no_s = df[df[col] == 0]
        has_placed = has_s[has_s["placed"] == 1]
        no_placed = no_s[no_s["placed"] == 1]
        skills_vs_salary.append(
            {
                "skill": label,
                "with_skill_count": int(len(has_s)),
                "with_skill_placement_rate": round((len(has_placed) / len(has_s)) * 100.0, 1) if len(has_s) else 0.0,
                "with_skill_avg_salary": round(float(has_placed["salary_lpa"].mean()), 2) if len(has_placed) else 0.0,
                "without_skill_placement_rate": round((len(no_placed) / len(no_s)) * 100.0, 1) if len(no_s) else 0.0,
                "without_skill_avg_salary": round(float(no_placed["salary_lpa"].mean()), 2) if len(no_placed) else 0.0,
            }
        )

    # Skill Score (0-4 count) vs Salary
    skill_count_rows = []
    for sc, grp in df.groupby("skill_score"):
        p_grp = grp[grp["placed"] == 1]
        skill_count_rows.append(
            {
                "skill_score": f"{int(sc)} Skills",
                "score_num": int(sc),
                "students": int(len(grp)),
                "placement_rate": round((len(p_grp) / len(grp)) * 100.0, 1) if len(grp) else 0.0,
                "avg_salary_lpa": round(float(p_grp["salary_lpa"].mean()), 2) if len(p_grp) else 0.0,
            }
        )
    skill_count_rows.sort(key=lambda x: x["score_num"])

    # Internships impact
    intern_rows = []
    for intr, grp in df.groupby("internships"):
        p_grp = grp[grp["placed"] == 1]
        intern_rows.append(
            {
                "internships": f"{int(intr)} Internships" if int(intr) != 1 else "1 Internship",
                "num": int(intr),
                "students": int(len(grp)),
                "placement_rate": round((len(p_grp) / len(grp)) * 100.0, 1) if len(grp) else 0.0,
                "avg_salary_lpa": round(float(p_grp["salary_lpa"].mean()), 2) if len(p_grp) else 0.0,
            }
        )
    intern_rows.sort(key=lambda x: x["num"])

    # Backlogs impact
    backlog_rows = []
    for bkl, grp in df.groupby("backlogs"):
        p_grp = grp[grp["placed"] == 1]
        backlog_rows.append(
            {
                "backlogs": f"{int(bkl)} Backlogs" if int(bkl) != 1 else "1 Backlog",
                "num": int(bkl),
                "students": int(len(grp)),
                "placement_rate": round((len(p_grp) / len(grp)) * 100.0, 1) if len(grp) else 0.0,
                "avg_salary_lpa": round(float(p_grp["salary_lpa"].mean()), 2) if len(p_grp) else 0.0,
            }
        )
    backlog_rows.sort(key=lambda x: x["num"])

    return {
        "dataset_name": "student_placement_salary_elite_v2.csv",
        "total_dataset_rows": int(len(df_all)),
        "filters": filter_options,
        "summary": {
            "total_students": total_students,
            "placed_count": placed_count,
            "unplaced_count": unplaced_count,
            "placement_rate": placement_rate,
            "avg_salary_lpa": avg_salary,
            "median_salary_lpa": median_salary,
            "max_salary_lpa": max_salary,
            "min_salary_lpa": min_salary,
            "avg_cgpa_placed": round(float(placed_df["cgpa"].mean()), 2) if placed_count else 0.0,
            "avg_cgpa_unplaced": round(float(unplaced_df["cgpa"].mean()), 2) if unplaced_count else 0.0,
            "avg_resume_score_placed": round(float(placed_df["resume_score"].mean()), 1) if placed_count else 0.0,
            "avg_resume_score_unplaced": round(float(unplaced_df["resume_score"].mean()), 1) if unplaced_count else 0.0,
        },
        "placement_by_branch": branch_rows,
        "placement_by_tier": tier_rows,
        "salary_by_role": role_rows,
        "salary_by_company_type": company_rows,
        "salary_distribution": salary_dist,
        "skills_vs_salary": skills_vs_salary,
        "skill_count_vs_salary": skill_count_rows,
        "internships_impact": intern_rows,
        "backlogs_impact": backlog_rows,
    }


def _get_salary_model(datasets_dir: str):
    """Train and cache a RandomForestRegressor on placed rows of student_placement_salary_elite_v2.csv."""
    if datasets_dir in _SALARY_MODEL_CACHE:
        return _SALARY_MODEL_CACHE[datasets_dir]

    df = _load_placement_df(datasets_dir)
    placed_df = df[df["placed"] == 1].copy()
    valid_roles = sorted([r for r in placed_df["job_role"].dropna().unique() if str(r).lower() != "none"])
    role_to_idx = {r: idx for idx, r in enumerate(valid_roles)}
    placed_df = placed_df[placed_df["job_role"].isin(valid_roles)].copy()
    placed_df["role_idx"] = placed_df["job_role"].map(role_to_idx)

    features = ["cgpa", "skill_score", "projects", "internships", "role_idx"]
    X = placed_df[features]
    y = placed_df["salary_lpa"]

    model = RandomForestRegressor(n_estimators=60, max_depth=8, random_state=42, n_jobs=-1)
    model.fit(X, y)

    cached = {
        "model": model,
        "placed_df": placed_df,
        "all_df": df,
        "role_to_idx": role_to_idx,
        "features": features,
    }
    _SALARY_MODEL_CACHE[datasets_dir] = cached
    return cached


def predict_expected_salary(
    datasets_dir: str,
    cgpa: float = 7.5,
    technical_skills_count: int = 8,
    projects_count: int = 2,
    internships_count: int = 1,
    target_role: str = "Data Analyst",
) -> dict:
    """Predict expected ₹ LPA package range and compare against student_placement_salary_elite_v2.csv benchmarks."""
    bundle = _get_salary_model(datasets_dir)
    model = bundle["model"]
    placed_df = bundle["placed_df"]
    all_df = bundle["all_df"]
    role_to_idx = bundle["role_to_idx"]

    cgpa_val = max(4.0, min(float(cgpa), 10.0))
    # Dataset skill_score ranges 0..4; map resume technical skills count (0..16+) cleanly onto 0..4
    if technical_skills_count <= 2:
        dataset_skill_score = 1
    elif technical_skills_count <= 6:
        dataset_skill_score = 2
    elif technical_skills_count <= 10:
        dataset_skill_score = 3
    else:
        dataset_skill_score = 4

    proj_val = max(0, min(int(projects_count), 8))
    intern_val = max(0, min(int(internships_count), 4))
    mapped_role = ROLE_MAP_TO_DATASET.get((target_role or "").strip().lower(), "Software Engineer")
    role_idx = role_to_idx.get(mapped_role, 0)

    input_df = pd.DataFrame(
        [[cgpa_val, dataset_skill_score, proj_val, intern_val, role_idx]],
        columns=bundle["features"],
    )
    predicted_lpa = round(float(model.predict(input_df)[0]), 2)

    # Cohort benchmark in dataset
    cohort = placed_df[
        (placed_df["job_role"] == mapped_role)
        & (placed_df["cgpa"].between(cgpa_val - 0.8, cgpa_val + 0.8))
    ]
    if len(cohort) < 15:
        cohort = placed_df[placed_df["job_role"] == mapped_role]

    cohort_std = float(cohort["salary_lpa"].std()) if len(cohort) > 1 else 6.0
    spread = round(min(max(cohort_std * 0.45, 3.5), 9.0), 2)
    range_low = round(max(10.0, predicted_lpa - spread), 2)
    range_high = round(predicted_lpa + spread, 2)

    # Placement probability estimate from similar cohort in all_df
    all_cohort = all_df[
        (all_df["cgpa"].between(cgpa_val - 0.8, cgpa_val + 0.8))
        & (all_df["skill_score"] >= max(0, dataset_skill_score - 1))
    ]
    placement_prob = round(float(all_cohort["placed"].mean()) * 100.0, 1) if len(all_cohort) > 0 else 85.0

    role_avg = round(float(placed_df[placed_df["job_role"] == mapped_role]["salary_lpa"].mean()), 2)
    cohort_avg = round(float(cohort["salary_lpa"].mean()), 2)
    overall_avg = round(float(placed_df["salary_lpa"].mean()), 2)

    return {
        "predicted_lpa": predicted_lpa,
        "range_low_lpa": range_low,
        "range_high_lpa": range_high,
        "placement_probability_pct": placement_prob,
        "mapped_dataset_role": mapped_role,
        "dataset_skill_score_mapped": dataset_skill_score,
        "benchmarks": [
            {"label": "Your Estimate", "salary_lpa": predicted_lpa},
            {"label": f"Similar Cohort ({mapped_role})", "salary_lpa": cohort_avg},
            {"label": f"{mapped_role} Avg", "salary_lpa": role_avg},
            {"label": "Dataset Overall Avg", "salary_lpa": overall_avg},
        ],
        "disclaimer": "Estimated compensation range modeled from historical student_placement_salary_elite_v2.csv trends for career guidance only.",
    }

