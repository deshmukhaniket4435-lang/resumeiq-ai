"""Resume text extraction (PDF via PyMuPDF, DOCX via python-docx) and truthful NLP entity/section parsing."""
import re
import json
import pymupdf
from docx import Document


EMAIL_REGEX = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")
PHONE_REGEX = re.compile(
    r"(?:(?:\+?\d{1,3}[\s.\-]?)?(?:\(?\d{3,5}\)?[\s.\-]?)?\d{3,5}[\s.\-]?\d{4,5})"
)
URL_REGEX = re.compile(r"(?:https?://|www\.)[^\s,;)\]]+|(?:github\.com|linkedin\.com)/[^\s,;)\]]+", re.IGNORECASE)

SECTION_ALIASES = {
    "summary": [
        "summary",
        "professional summary",
        "career objective",
        "objective",
        "profile",
        "about me",
    ],
    "education": [
        "education",
        "academic background",
        "academic qualifications",
        "educational qualifications",
        "qualifications",
        "academics",
    ],
    "skills": [
        "skills",
        "technical skills",
        "core competencies",
        "key skills",
        "technologies",
        "tech stack",
        "skills & tools",
        "tools & technologies",
    ],
    "projects": [
        "projects",
        "academic projects",
        "personal projects",
        "key projects",
        "selected projects",
        "major projects",
    ],
    "experience": [
        "experience",
        "work experience",
        "professional experience",
        "employment history",
        "internships",
        "internship experience",
        "work history",
    ],
    "certifications": [
        "certifications",
        "certificates",
        "licenses & certifications",
        "courses & certifications",
        "training & certifications",
        "achievements & certifications",
    ],
    "achievements": [
        "achievements",
        "awards",
        "honors",
        "extracurricular activities",
        "activities",
    ],
}

DEGREE_PATTERN = re.compile(
    r"\b(?:b\.?\s?sc\.?|b\.?\s?tech\.?|b\.?\s?e\.?|b\.?\s?c\.?\s?a\.?|m\.?\s?sc\.?|m\.?\s?tech\.?|m\.?\s?c\.?\s?a\.?|m\.?\s?b\.?\s?a\.?|ph\.?\s?d\.?|bachelor(?:'s)?|master(?:'s)?|diploma|associate degree|high school|hsc|ssc)\b",
    re.IGNORECASE,
)

HEADER_NOISE = {
    "resume",
    "curriculum vitae",
    "cv",
    "biodata",
    "profile",
    "contact",
    "personal details",
}


def extract_text_from_pdf(filepath: str) -> str:
    """Extract readable text from a PDF file using PyMuPDF."""
    pages_text = []
    with pymupdf.open(filepath) as doc:
        for page in doc:
            txt = page.get_text("text") or ""
            if txt.strip():
                pages_text.append(txt)
    full_text = "\n".join(pages_text).strip()
    if not full_text:
        raise ValueError(
            "No extractable text found in PDF. Scanned image-only PDFs are not supported."
        )
    return _normalize_text(full_text)


def extract_text_from_docx(filepath: str) -> str:
    """Extract readable text from DOCX paragraphs and tables using python-docx."""
    doc = Document(filepath)
    chunks = []
    for para in doc.paragraphs:
        txt = para.text.strip()
        if txt:
            chunks.append(txt)

    for table in doc.tables:
        for row in table.rows:
            row_cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if row_cells:
                chunks.append(" | ".join(dict.fromkeys(row_cells)))

    full_text = "\n".join(chunks).strip()
    if not full_text:
        raise ValueError("No readable text found in the DOCX document.")
    return _normalize_text(full_text)


def extract_text_from_file(filepath: str, file_type: str) -> str:
    ext = file_type.lower().strip()
    if ext == "pdf":
        return extract_text_from_pdf(filepath)
    if ext == "docx":
        return extract_text_from_docx(filepath)
    raise ValueError(f"Unsupported file format: {file_type}")


def _normalize_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def _detect_heading(line: str) -> str | None:
    """Return canonical section name if line looks like a section header."""
    cleaned = re.sub(r"^[\s\-•*|:#]+|[\s\-•*|:#]+$", "", line).lower()
    if not cleaned or len(cleaned) > 45:
        return None
    for section, aliases in SECTION_ALIASES.items():
        if cleaned in aliases:
            return section
    return None


def _split_sections(text: str) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {"header": []}
    current_section = "header"

    for raw_line in text.split("\n"):
        line = raw_line.strip()
        if not line:
            continue
        detected = _detect_heading(line)
        if detected:
            current_section = detected
            sections.setdefault(current_section, [])
            continue
        sections.setdefault(current_section, []).append(line)

    return sections


def _extract_full_name(header_lines: list[str]) -> str | None:
    """Extract candidate full name strictly from top lines if clearly present."""
    for line in header_lines[:6]:
        candidate = re.sub(r"^(?:name\s*:\s*)", "", line, flags=re.IGNORECASE).strip()
        # Strip inline contact tokens if someone wrote "Jane Doe | jane@email.com"
        if "|" in candidate:
            candidate = candidate.split("|", 1)[0].strip()
        if not candidate:
            continue
        low = candidate.lower()
        if low in HEADER_NOISE:
            continue
        if EMAIL_REGEX.search(candidate) or URL_REGEX.search(candidate):
            continue
        if any(ch.isdigit() for ch in candidate):
            continue
        words = [w for w in re.split(r"\s+", candidate) if w]
        if 2 <= len(words) <= 4 and all(re.match(r"^[A-Za-z.'\-]+$", w) for w in words):
            return candidate
    return None


def _extract_phone(text: str) -> str | None:
    for match in PHONE_REGEX.finditer(text):
        raw = match.group(0).strip()
        digits = re.sub(r"\D", "", raw)
        # Filter out year ranges like 2022-2025 or short numbers
        if 10 <= len(digits) <= 15 and not re.match(r"^(19|20)\d{2}(19|20)\d{2}$", digits):
            return raw
    return None


def _extract_skills(text: str, skills_catalog: list) -> tuple[list[str], list[str]]:
    """Match technical and soft skills against the database skills catalog."""
    technical = []
    soft = []
    seen_norm = set()

    for skill in skills_catalog:
        try:
            aliases = json.loads(skill.aliases_json) if skill.aliases_json else []
        except (ValueError, TypeError):
            aliases = []
        terms = [skill.name] + [a for a in aliases if a]

        matched = False
        for term in terms:
            term_clean = term.strip()
            if not term_clean:
                continue

            # Single-letter skills like C and R require case-sensitive boundary matching
            if term_clean in {"C", "R"}:
                pattern = rf"(?<![A-Za-z0-9_.+#\-]){re.escape(term_clean)}(?![A-Za-z0-9_+#.\-])"
                if re.search(pattern, text):
                    matched = True
                    break
            else:
                pattern = rf"(?<![A-Za-z0-9_]){re.escape(term_clean)}(?![A-Za-z0-9_])"
                if re.search(pattern, text, flags=re.IGNORECASE):
                    matched = True
                    break

        if matched and skill.normalized_name not in seen_norm:
            seen_norm.add(skill.normalized_name)
            if skill.category.lower() == "soft skill":
                soft.append(skill.name)
            else:
                technical.append(skill.name)

    return technical, soft


def _group_section_items(lines: list[str]) -> list[str]:
    """Group multi-line bullets or entries cleanly without inventing content."""
    if not lines:
        return []
    items = []
    buffer = []
    for line in lines:
        stripped = line.lstrip("•-*▪◦ ").strip()
        if not stripped:
            continue
        is_new_bullet = line.startswith(("•", "-", "*", "▪", "◦"))
        if is_new_bullet and buffer:
            items.append(" ".join(buffer))
            buffer = [stripped]
        elif len(stripped) < 90 and not stripped.endswith(".") and buffer and len(" ".join(buffer)) > 110:
            items.append(" ".join(buffer))
            buffer = [stripped]
        else:
            buffer.append(stripped)
    if buffer:
        items.append(" ".join(buffer))
    return items


def _extract_education(sections: dict[str, list[str]], full_text: str) -> list[str]:
    edu_lines = sections.get("education", [])
    if edu_lines:
        return _group_section_items(edu_lines)

    # Fallback: search lines mentioning degree patterns without fabricating anything
    found = []
    for line in full_text.split("\n"):
        clean = line.strip()
        if clean and DEGREE_PATTERN.search(clean):
            found.append(clean)
    return list(dict.fromkeys(found))[:6]


def _estimate_experience_years(experience_items: list[str], full_text: str) -> float:
    """Estimate years only from explicit mentions or year spans in experience text."""
    exp_text = "\n".join(experience_items) if experience_items else ""
    explicit = re.findall(r"(\d+(?:\.\d+)?)\+?\s*(?:years?|yrs?)\s+(?:of\s+)?experience", full_text, re.IGNORECASE)
    if explicit:
        try:
            return round(max(float(x) for x in explicit), 1)
        except ValueError:
            pass

    if not exp_text:
        return 0.0

    # Check month/year or year ranges like 2023 - 2025 or Jan 2024 - Jun 2024
    year_ranges = re.findall(r"\b(20\d{2})\s*[-–to]+\s*(20\d{2}|present|current)\b", exp_text, re.IGNORECASE)
    total_years = 0.0
    for start_str, end_str in year_ranges:
        start_y = int(start_str)
        end_y = 2026 if end_str.lower() in {"present", "current"} else int(end_str)
        if 0 <= (end_y - start_y) <= 20:
            total_years += max(0.5, float(end_y - start_y))
    if total_years > 0:
        return round(min(total_years, 25.0), 1)

    if any("intern" in item.lower() for item in experience_items):
        return 0.5
    return 1.0 if experience_items else 0.0


def parse_resume_text(text: str, skills_catalog: list) -> dict:
    """Extract structured resume entities strictly from actual text."""
    sections = _split_sections(text)
    header_lines = sections.get("header", [])

    full_name = _extract_full_name(header_lines)
    email_match = EMAIL_REGEX.search(text)
    email = email_match.group(0) if email_match else None
    phone = _extract_phone(text)
    links = list(dict.fromkeys(m.group(0) for m in URL_REGEX.finditer(text)))

    technical_skills, soft_skills = _extract_skills(text, skills_catalog)
    education = _extract_education(sections, text)
    projects = _group_section_items(sections.get("projects", []))
    work_experience = _group_section_items(sections.get("experience", []))
    certifications = _group_section_items(sections.get("certifications", []))
    summary_text = " ".join(sections.get("summary", [])) or None
    estimated_years = _estimate_experience_years(work_experience, text)

    return {
        "full_name": full_name,
        "email": email,
        "phone": phone,
        "links": links,
        "summary": summary_text,
        "education": education,
        "technical_skills": technical_skills,
        "soft_skills": soft_skills,
        "projects": projects,
        "work_experience": work_experience,
        "certifications": certifications,
        "estimated_experience_years": estimated_years,
        "detected_sections": [k for k, v in sections.items() if k != "header" and v],
    }
