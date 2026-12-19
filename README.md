# ResumeIQ — AI-Based Resume Analyzer & Intelligent Job Recommendation System

> **Final Year B.Sc. Computer Science Project**  
> A full-stack AI/ML career intelligence platform for automated PDF/DOCX resume parsing, transparent ATS-style scoring, TF-IDF + Cosine Similarity job matching, custom Job Description matching, skill-gap diagnostics, Coursera course recommendations, Random Forest salary prediction, Placement Cell (TPO) bulk candidate ranking, and placement analytics.

---

## 1. System Architecture

ResumeIQ follows a modular **3-tier Client–Server architecture** combining a React + Vite single-page application, a Flask REST API with JWT security and NLP/ML services, and a relational SQLite database backed by curated CSV datasets.

```text
+----------------------------------------------------------------------------------------+
|                           CLIENT TIER (React 18 + Vite @ :5173)                        |
|                                                                                        |
|  Public Pages: Landing, Login, Register                                                |
|  Student Pages: Dashboard, Upload Resume, Resume Analysis, Job Recommendations,          |
|                 Skill Gap, Course Recommendations, Placement & Salary Analytics,       |
|                 TPO Bulk Ranking, Analysis History & Compare, Profile                  |
|  Admin Pages:   Admin Dashboard (Analytics, User RBAC, Job & Category CRUD)            |
|                                                                                        |
|  UI Stack: Tailwind CSS | Recharts (SVG Charts) | Lucide Icons | Axios (/api proxy)    |
+-------------------------------------------+--------------------------------------------+
                                            | HTTPS / HTTP REST (JSON + Multipart Upload)
                                            | Authorization: Bearer <HS256 JWT>
                                            v
+----------------------------------------------------------------------------------------+
|                      APPLICATION & AI/ML TIER (Flask API @ :5000)                      |
|                                                                                        |
|  [Security & Middleware]                                                               |
|   - auth_decorators.py : PyJWT HS256 token verification, role-based access (user/admin)|
|   - file_security.py   : Extension check, 5 MB limit, magic-byte validation, UUID save |
|                                                                                        |
|  [REST Blueprints (backend/app/routes/)]                                               |
|   - /api/auth       - /api/resumes     - /api/jobs      - /api/courses                 |
|   - /api/placement  - /api/tpo         - /api/admin     - /api/health                  |
|                                                                                        |
|  [Core NLP / ML Services (backend/app/services/)]                                      |
|   1. resume_parser.py      : PyMuPDF & python-docx text extraction + regex/alias NER   |
|   2. resume_analyzer.py    : Weighted 0-100 scoring + NLTK keyword extraction          |
|   3. bullet_rewriter.py    : Weak passive-verb detection & quantified rewrite engine   |
|   4. job_recommender.py    : Scikit-learn TF-IDF + Cosine Similarity + Custom JD Match |
|   5. skill_gap_service.py  : Mandatory/optional requirement diff + learning guides     |
|   6. course_recommender.py : TF-IDF + skill-expansion ranking over 623 Coursera items  |
|   7. placement_analytics.py: Pandas EDA + RandomForestRegressor salary estimator       |
|   8. tpo_service.py        : Multi-upload & local folder bulk resume shortlisting      |
|   9. pdf_report_service.py : ReportLab structured A4 PDF analysis report generator     |
+-------------------------------------------+--------------------------------------------+
                                            | SQLAlchemy ORM (FK PRAGMA ON) / File I/O
                                            v
+----------------------------------------------------------------------------------------+
|                                  DATA & STORAGE TIER                                   |
|                                                                                        |
|  SQLite Database (backend/database/resume_analyzer.db - 10 Normalized Tables)          |
|   users | resumes | resume_analysis | skills | jobs | job_requirements                 |
|   job_recommendations | courses | course_recommendations | analysis_history            |
|                                                                                        |
|  Private File Store (backend/uploads/) : UUID-renamed PDF/DOCX documents               |
|  CSV Datasets (backend/datasets/)                                                      |
|   - coursera_course_dataset_v2_no_null.csv (623 records)                               |
|   - coursera_course_dataset_v3.csv         (623 enriched records)                      |
|   - job_title_des.csv                      (2,277 industry job descriptions)           |
|   - student_placement_salary_elite_v2.csv  (9,000 placement & salary records)          |
+----------------------------------------------------------------------------------------+
```

---

## 2. Technology Stack

| Layer | Technologies & Libraries |
| :--- | :--- |
| **Frontend** | React 18 (`^18.3.1`), Vite (`^7.x`), React Router DOM (`^6.29.0`), Tailwind CSS (`^3.4.17`), Recharts (`^2.15.1`), Lucide React (`^0.479.0`), Axios (`^1.8.4`) |
| **Backend Web Framework** | Python 3.13, Flask (`>=3.1.0`), Flask-CORS (`>=5.0.0`), Flask-SQLAlchemy (`>=3.1.1`), SQLAlchemy (`>=2.0.36`), python-dotenv (`>=1.0.1`) |
| **Authentication & Security** | PyJWT (`>=2.9.0`, HS256), Werkzeug (`>=3.1.0` password hashing & `secure_filename`), magic-byte signature verification |
| **Document Parsing & PDF Export** | PyMuPDF (`pymupdf >=1.24.0`), `python-docx (>=1.1.2)`, ReportLab (`reportlab >=4.2.0`) |
| **AI / ML & NLP** | Scikit-learn (`>=1.6.0`: `TfidfVectorizer`, `cosine_similarity`, `RandomForestRegressor`), NLTK (`>=3.9.1`: `RegexpTokenizer`, stopwords), Pandas (`>=2.2.0`), NumPy (`>=2.1.0`) |
| **Database** | SQLite with SQLAlchemy ORM (`PRAGMA foreign_keys=ON` enforced per connection) |
| **Testing** | Pytest (`>=8.3.0`) — 11 automated end-to-end API & ML tests |

---

## 3. Folder Structure

```text
resume-analyzer/
├── Open_ResumeIQ.bat                  # One-click Windows launcher (starts Flask :5000, Vite :5173, opens browser)
├── Close_ResumeIQ.bat                 # Clean Windows shutdown script (stops processes on ports 5000 & 5173)
├── README.md                          # Project architecture, algorithms, API & setup documentation
├── VIVA_PREP.md                       # 2-minute demo script, code-to-concept map & 20 viva Q&As
├── sample_resumes/
│   ├── Sample_Data_Analyst_Resume.pdf
│   └── Sample_FullStack_Resume.docx
├── backend/
│   ├── run.py                         # Flask entry point (127.0.0.1:5000)
│   ├── requirements.txt               # Python dependencies
│   ├── pytest.ini                     # Pytest configuration
│   ├── .env.example                   # Environment template
│   ├── app/
│   │   ├── __init__.py                # Flask app factory, CORS, error handlers, DB init & migration
│   │   ├── config.py                  # Config & TestConfig (5 MB upload limit, JWT expiry, paths)
│   │   ├── extensions.py              # Shared SQLAlchemy db instance
│   │   ├── models/__init__.py         # 10 SQLAlchemy ORM models
│   │   ├── routes/
│   │   │   ├── auth.py                # /api/auth/* (register, login, logout, me, profile)
│   │   │   ├── resumes.py             # /api/resumes/* (upload, list, get, compare, export-pdf, reanalyze, delete, history, dashboard)
│   │   │   ├── jobs.py                # /api/jobs/* (list, categories, skills, recommendations, role-identification, skill-gap, custom-jd-match)
│   │   │   ├── courses.py             # /api/courses/* (catalog, recommendations)
│   │   │   ├── placement.py           # /api/placement/* (analytics, predict-salary)
│   │   │   ├── tpo.py                 # /api/tpo/* (folder-info, bulk rank)
│   │   │   └── admin.py               # /api/admin/* (analytics, users RBAC, jobs CRUD, category rename)
│   │   ├── services/
│   │   │   ├── resume_parser.py       # PyMuPDF / python-docx extraction & truthful section/entity parsing
│   │   │   ├── resume_analyzer.py     # Weighted ATS-style scoring & NLTK keyword extraction
│   │   │   ├── bullet_rewriter.py     # Weak bullet detector & action-verb/metric rewriter
│   │   │   ├── job_recommender.py     # TF-IDF job matching, 2,277-row role identification, custom JD matcher
│   │   │   ├── skill_gap_service.py   # Target job skill diff, study tips & Coursera links
│   │   │   ├── course_recommender.py  # TF-IDF + skill-expansion course recommender (623 courses)
│   │   │   ├── placement_analytics.py # 9,000-row EDA & RandomForestRegressor salary predictor
│   │   │   ├── tpo_service.py         # Bulk multi-file / local folder candidate ranking
│   │   │   ├── pdf_report_service.py  # ReportLab PDF evaluation report builder
│   │   │   └── seed_data.py           # Seeds 53 canonical skills, 40 sample jobs (10 categories), 623 courses, demo users
│   │   └── utils/
│   │       ├── auth_decorators.py     # create_access_token, token_required, admin_required
│   │       └── file_security.py       # Extension, size, magic-byte & UUID storage validation
│   ├── datasets/                      # Coursera, Job Title/Description, Placement CSVs
│   ├── database/                      # SQLite database file (resume_analyzer.db)
│   ├── uploads/                       # Private UUID-named uploaded resumes
│   └── tests/
│       └── test_api.py                # 11 automated pytest suites
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.js                 # Dev server (:5173) with /api -> http://127.0.0.1:5000 proxy
    ├── tailwind.config.js
    └── src/
        ├── App.jsx                    # 14 routed pages + ProtectedRoute guards
        ├── main.jsx
        ├── index.css
        ├── context/                   # AuthContext, ThemeContext (Dark/Light), ToastContext
        ├── hooks/useAsync.js
        ├── services/api.js            # Axios client & modular API helpers
        ├── components/                # Layout, ProtectedRoute, ScoreRing, ProgressBar, LoadingSpinner, CustomJdMatcher
        └── pages/                     # Landing, Login, Register, Dashboard, Upload, Analysis, Jobs,
                                       # SkillGap, Courses, PlacementAnalytics, TpoBulkRanking, History, Profile, AdminDashboard
```

---

## 4. How the ATS Score & Skill Matching Algorithm Works

ResumeIQ is designed around **truthful extraction** (never fabricating missing candidate fields) and **explainable, deterministic NLP/ML scoring**:

### A. File Validation & Text Extraction (`utils/file_security.py` & `services/resume_parser.py`)
1. **Security Validation (`validate_and_save_resume`)**: Checks allowed extensions (`pdf`, `docx`), enforces a `5 MB` size cap (`MAX_CONTENT_LENGTH`), verifies binary magic bytes (`%PDF` for PDF, `PK\x03\x04` ZIP header for DOCX), and stores the file under a random `uuid4().hex` filename.
2. **PDF & DOCX Extraction (`extract_text_from_pdf`, `extract_text_from_docx`)**:
   - **PDF**: Iterates pages via `pymupdf.open(filepath)` (`page.get_text("text")`). Raises a validation error on image-only/scanned PDFs with no extractable text.
   - **DOCX**: Extracts both `doc.paragraphs` and deduplicated `doc.tables` cell text via `python-docx`.
3. **Structured Section & Entity Parsing (`parse_resume_text`)**:
   - `_split_sections()` groups lines under canonical headings (`summary`, `education`, `skills`, `projects`, `experience`, `certifications`, `achievements`) using `SECTION_ALIASES`.
   - `_extract_full_name()`, `EMAIL_REGEX`, `_extract_phone()` (filtering 10–15 digits while excluding year ranges), and `URL_REGEX` extract header/contact metadata.
   - `_extract_skills()` matches text against **53 canonical skills** and their aliases from the `skills` table (`SKILLS_CATALOG`). Single-letter skills (`C`, `R`) use case-sensitive boundary regexes (`(?<![A-Za-z0-9_.+#\-])`), while multi-character skills use case-insensitive word-boundary regexes.
   - `_estimate_experience_years()` parses explicit `"X years experience"` strings or `YYYY - YYYY/Present` spans (defaulting to `0.5` for internships if no year range is given, or `0.0` for freshers).

### B. Estimated Resume / ATS Score Formula (`services/resume_analyzer.py` -> `analyze_resume`)
The overall score (0–100) combines four weighted dimension scores plus up to **10 bonus points**:

1. **Technical Skills Score (`technical_skills_score`, 0–100)**:
   $$\text{tech\_score} = \min\left(100.0,\; \frac{\min(\text{skill\_count}, 12)}{12.0} \times 85.0 + \min(\text{soft\_skills\_count}, 3) \times 5.0\right)$$
2. **Education Score (`education_score`, 0–100)**:
   - `20.0` base if any education entry exists + `50.0` for a recognized CS/IT/Data degree (`B.Sc`, `B.Tech`, `B.E`, `BCA`, `M.Sc`, `M.Tech`, `MCA`, etc.; `+30.0` for other degrees) + `15.0` if graduation year is present + `15.0` if CGPA/GPA/percentage/distinction is present.
3. **Project Score (`project_score`, 0–100)**:
   - `0.0` if no projects detected; otherwise `min(proj_count, 3) * 24.0` (up to `72.0`) + `min(tech_mentions_in_projects * 4.0, 18.0)` + `10.0` if quantifiable metrics or `>= 3` action verbs are found (else `4.0`).
4. **Experience Score (`experience_score`, 0–100)**:
   - Fresher baseline (no experience entries & `0` years): `15.0` if `proj_count >= 2` else `5.0`.
   - With experience: `min(100.0, 35.0 + min(exp_count, 3) * 12.0 + min(est_years, 3.0) * 8.0 + min(action_verbs_found, 5) * 3.0)`.
5. **Composite Overall Score (`overall_score`, 0–100)**:
   $$\text{overall\_score} = \min\Big(100.0,\; 0.35\cdot\text{tech\_score} + 0.20\cdot\text{edu\_score} + 0.25\cdot\text{proj\_score} + 0.20\cdot\text{exp\_score} + \text{bonus}\Big)$$
   where `bonus` awards up to `+4.0` for certifications (`2.0` each), `+2.0` for complete contact info (email + phone), `+2.0` for GitHub/LinkedIn/portfolio URLs, and `+2.0` for measurable numeric metrics.
6. **NLP Keywords & Missing Skills**:
   - `extract_top_keywords()` uses `nltk.tokenize.RegexpTokenizer(r"[A-Za-z][A-Za-z0-9+#.\-]{1,}")` with NLTK English stopwords + resume stopwords.
   - `_compute_missing_skills()` identifies up to 8 frequent missing skills from jobs matching the candidate's `target_role` / `interests` (or highest skill-overlap jobs).

### C. Job Recommendation, Role Identification & Custom JD Matching (`services/job_recommender.py`)
- **Job Compatibility Ranking (`recommend_jobs`)**:
  Vectorizes the candidate profile (`raw_text` + `3x` skills + target role + interests + education) alongside all active jobs (`title` + `category` + `description` + `3x` required skills) using `TfidfVectorizer(stop_words="english", ngram_range=(1, 2), max_features=3500)` and `cosine_similarity`:
  $$\text{compatibility\_score} = \Big(0.45\cdot\text{skill\_ratio} + 0.30\cdot\min(\text{tfidf\_sim}\times 1.4, 1.0) + 0.10\cdot\text{edu\_fit} + 0.08\cdot\text{exp\_fit} + 0.07\cdot\text{interest\_score}\Big)\times 100$$
  where `skill_ratio` uses requirement weights (`1.2` for core mandatory skills, `1.0` otherwise).
- **Industry Role Identification (`identify_job_roles`)**:
  Lazily vectorizes all **2,277 records** in `job_title_des.csv` (`max_features=5000`, `ngram_range=(1, 2)`), computes cosine similarity against the resume, and blends top matches per role title via `(0.65 * best_score + 0.35 * avg_top_5) * 145.0` (capped at `100.0`).
- **Custom JD Matcher (`match_custom_jd`)**:
  Extracts skills (`_extract_skills`) and top 18 NLP keywords (`extract_top_keywords`) from any pasted Job Description, computes TF-IDF cosine similarity (`max_features=3000`), and outputs:
  $$\text{custom\_jd\_match\_score} = \Big(0.50\cdot\text{skill\_ratio} + 0.30\cdot\min(\text{tfidf\_sim}\times 1.45, 1.0) + 0.20\cdot\text{kw\_ratio}\Big)\times 100$$

### D. Additional Intelligent Modules
- **Course Recommendation (`course_recommender.py` -> `recommend_courses`)**: Expands abbreviations via `SKILL_EXPANSIONS`, vectorizes **623 Coursera courses** (`TfidfVectorizer`, `max_features=4000`), and blends `0.48 * missing_coverage + 0.37 * min(sim * 1.8, 1.0) + 0.08 * role_bonus + 0.07 * rating_norm`.
- **ATS Weak Bullet Rewriter (`bullet_rewriter.py` -> `analyze_and_rewrite_bullets`)**: Detects passive starters (`WEAK_STARTER_PATTERNS`, e.g., *"Worked on"*, *"Responsible for"*) and missing numeric metrics (`METRIC_REGEX`), rewriting them with strong action verbs and measurable impact placeholders.
- **Expected Salary Predictor (`placement_analytics.py` -> `predict_expected_salary`)**: Trains a cached `RandomForestRegressor(n_estimators=60, max_depth=8, random_state=42)` on placed student records in `student_placement_salary_elite_v2.csv` (`9,000` rows) using `["cgpa", "skill_score", "projects", "internships", "role_idx"]` to output an estimated INR LPA package range, placement probability, and cohort benchmarks.

---

## 5. REST API Endpoints

| Blueprint / Prefix | Method & Path | Auth | Description |
| :--- | :--- | :---: | :--- |
| **Health** | `GET /api/health` | Public | Returns service health status (`{"status": "ok"}`). |
| **Auth** (`/api/auth`) | `POST /api/auth/register` | Public | Register a new student account (`role="user"`) and return JWT. |
| | `POST /api/auth/login` | Public | Authenticate credentials and return HS256 JWT + user profile. |
| | `POST /api/auth/logout` | JWT | Authenticated logout confirmation. |
| | `GET /api/auth/me` | JWT | Fetch current user profile, uploaded resume count, and analysis count. |
| | `PUT /api/auth/profile` | JWT | Update profile fields, target role, interests, or password. |
| **Resumes** (`/api/resumes`) | `POST /api/resumes/upload` | JWT | Upload PDF/DOCX (`file`), extract text, score, match jobs/courses, identify roles, rewrite bullets. |
| | `GET /api/resumes` | JWT | List current user's uploaded resumes with latest analysis summary. |
| | `GET /api/resumes/<id>` | JWT | Fetch single resume (owner only), analysis, job/course recs, roles, bullet rewrites. |
| | `GET /api/resumes/analysis/<analysis_id>` | JWT | Fetch a specific saved analysis report (owner only). |
| | `GET /api/resumes/analysis/<analysis_id>/export-pdf` | JWT | Generate and download structured ReportLab PDF report. |
| | `GET /api/resumes/compare?first_id=&second_id=` | JWT | Before-vs-after diff of scores, added skills, and resolved missing skills. |
| | `POST /api/resumes/<id>/reanalyze` | JWT | Re-run parsing and scoring pipeline against updated profile and active jobs. |
| | `DELETE /api/resumes/<id>` | JWT | Delete resume, stored UUID file, and cascade-delete analysis records. |
| | `GET /api/resumes/history` | JWT | Chronological analysis timeline for the logged-in user. |
| | `GET /api/resumes/dashboard` | JWT | Aggregated KPIs, score trend series, top job/course recommendations, and history. |
| **Jobs** (`/api/jobs`) | `GET /api/jobs` | Public | List active sample/admin jobs (supports `category`, `search`). |
| | `GET /api/jobs/categories` | Public | List active job categories with counts (10 seeded CS tracks). |
| | `GET /api/jobs/skills` | Public | List canonical skills catalog (`53` skills). |
| | `GET /api/jobs/recommendations` | JWT | Ranked TF-IDF job matches + `job_title_des.csv` role identification. |
| | `GET /api/jobs/role-identification` | JWT | Top industry roles identified from `job_title_des.csv`. |
| | `POST /api/jobs/skill-gap` | JWT | Compare resume or custom skill list against a target `job_id`. |
| | `POST /api/jobs/custom-jd-match` | JWT | Compare latest/selected resume against any pasted custom Job Description. |
| **Courses** (`/api/courses`) | `GET /api/courses` | Public | Browse/search 623 Coursera programs (`search`, `level`, `limit`). |
| | `GET / POST /api/courses/recommendations` | JWT | Personalized Coursera recommendations from missing skills, role, and interests. |
| **Placement** (`/api/placement`) | `GET /api/placement/analytics` | JWT | Aggregated EDA metrics & charts across 9,000 rows (`branch`, `college_tier`, `company_type`) + resume auto-fill defaults. |
| | `POST /api/placement/predict-salary` | JWT | Random Forest expected salary (LPA) range & placement probability predictor. |
| **TPO** (`/api/tpo`) | `GET /api/tpo/folder-info` | JWT | Check availability and resume count of local bulk folder (`LOCAL_RESUMES_DIR`). |
| | `POST /api/tpo/rank` | JWT | Bulk rank multi-uploaded PDF/DOCX files or local folder resumes against a job or custom JD. |
| **Admin** (`/api/admin`) | `GET /api/admin/analytics` | Admin | System-wide users, resumes, analyses, average score, category & skill distributions. |
| | `GET /api/admin/users` | Admin | List all registered users with resume and analysis counts. |
| | `PATCH /api/admin/users/<user_id>/status` | Admin | Activate or deactivate a user account. |
| | `GET / POST /api/admin/jobs` | Admin | List all jobs or create a new job with synced skill requirements. |
| | `PUT / DELETE /api/admin/jobs/<job_id>` | Admin | Edit or delete a job posting. |
| | `GET /api/admin/categories` & `POST /api/admin/categories/rename` | Admin | View or bulk-rename job categories. |

---

## 6. Setup & Run Instructions (Windows)

### Prerequisites
- **Python 3.11+** (tested on Python 3.13.14)
- **Node.js 18+** (tested on Node v24.19.0)

### Option A: One-Click Launcher (Recommended for Live Demo)
Double-click or run from Command Prompt inside `D:\Field Project 2\resume-analyzer`:
- **Start App**: `Open_ResumeIQ.bat` — Automatically verifies `.venv`, `.env`, and `node_modules`, starts Flask (`:5000`) and Vite (`:5173`) in minimized windows, waits until both ports are listening, and opens `http://localhost:5173`.
- **Stop App**: `Close_ResumeIQ.bat` — Cleanly terminates the backend and frontend process trees on ports `5000` and `5173` and closes their terminal windows.

### Option B: Manual Setup via Windows PowerShell

**1. Start the Backend (`http://127.0.0.1:5000`)**
```powershell
cd "D:\Field Project 2\resume-analyzer\backend"
python -m venv .venv
& ".\.venv\Scripts\python.exe" -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
& ".\.venv\Scripts\python.exe" run.py
```

**2. Start the Frontend (`http://localhost:5173`)** *(New PowerShell Window; use `npm.cmd` on systems restricting `npm.ps1`)*
```powershell
cd "D:\Field Project 2\resume-analyzer\frontend"
npm.cmd install
npm.cmd run dev
```

### Demo Credentials & Sample Files
- **Student Demo Account**: `student@resumeai.local` / `Student@123`
- **Admin Demo Account**: `admin@resumeai.local` / `Admin@123`
- **Sample Resumes**: `sample_resumes/Sample_Data_Analyst_Resume.pdf` and `sample_resumes/Sample_FullStack_Resume.docx`

---

## 7. Verification & Automated Testing

```powershell
# Backend automated test suite (11 tests covering auth, parsing, scoring, RBAC, courses, placement, custom JD, salary ML, PDF export, compare, TPO bulk rank)
cd "D:\Field Project 2\resume-analyzer\backend"
& ".\.venv\Scripts\python.exe" -m pytest -v

# Frontend production bundle check
cd "D:\Field Project 2\resume-analyzer\frontend"
npm.cmd run build
```

> **Academic Transparency Notice**: All 40 seeded job openings in the `jobs` table are sample academic openings (`is_sample = True`) across 10 CS categories. Resume scores and salary predictions are estimated career guidance outputs generated from heuristic NLP/ML models and historical dataset trends, not official employer ATS decisions.
