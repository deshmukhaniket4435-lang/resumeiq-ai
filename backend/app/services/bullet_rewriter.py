"""ATS Weak Bullet-Point Detector & Action-Verb Rewriter Service."""
import re

WEAK_STARTER_PATTERNS = [
    (re.compile(r"^(?:[-•*▪◦]\s*)?(worked\s+on)\b", re.IGNORECASE), "Worked on", "Engineered"),
    (re.compile(r"^(?:[-•*▪◦]\s*)?(responsible\s+for)\b", re.IGNORECASE), "Responsible for", "Spearheaded"),
    (re.compile(r"^(?:[-•*▪◦]\s*)?(helped\s+(?:with|in|to)?)\b", re.IGNORECASE), "Helped with", "Collaborated to deliver"),
    (re.compile(r"^(?:[-•*▪◦]\s*)?(assisted\s+(?:with|in)?)\b", re.IGNORECASE), "Assisted in", "Supported and executed"),
    (re.compile(r"^(?:[-•*▪◦]\s*)?(involved\s+in)\b", re.IGNORECASE), "Involved in", "Contributed directly to"),
    (re.compile(r"^(?:[-•*▪◦]\s*)?(handled)\b", re.IGNORECASE), "Handled", "Managed and streamlined"),
    (re.compile(r"^(?:[-•*▪◦]\s*)?(made)\b", re.IGNORECASE), "Made", "Built"),
    (re.compile(r"^(?:[-•*▪◦]\s*)?(did)\b", re.IGNORECASE), "Did", "Executed"),
    (re.compile(r"^(?:[-•*▪◦]\s*)?(tasked\s+with)\b", re.IGNORECASE), "Tasked with", "Owned and delivered"),
    (re.compile(r"^(?:[-•*▪◦]\s*)?(participated\s+in)\b", re.IGNORECASE), "Participated in", "Actively contributed to"),
]

STRONG_ACTION_VERBS = {
    "architected", "automated", "built", "created", "delivered", "deployed", "designed",
    "developed", "engineered", "evaluated", "executed", "implemented", "improved",
    "increased", "integrated", "launched", "led", "managed", "optimized", "reduced",
    "researched", "spearheaded", "streamlined", "tested", "trained", "validated",
}

METRIC_REGEX = re.compile(r"\b\d+(?:\.\d+)?%|\b\d{2,}\+?|\$\d+|\b\d+\s*(?:x|ms|sec|hrs|hours|users|records|datasets)\b", re.IGNORECASE)


def _clean_line(line: str) -> str:
    return re.sub(r"^[•\-*▪◦\s]+", "", line).strip()


def _detect_tools_in_line(line: str, candidate_skills: list[str]) -> list[str]:
    low = line.lower()
    return [s for s in candidate_skills if s.lower() in low][:3]


def analyze_and_rewrite_bullets(raw_text: str, parsed_data: dict, max_items: int = 6) -> list[dict]:
    """Scan actual resume lines for passive/weak phrasing or missing metrics and propose ATS rewrites."""
    candidate_skills = parsed_data.get("technical_skills", []) or []
    candidate_lines = []

    for item in (parsed_data.get("work_experience", []) or []) + (parsed_data.get("projects", []) or []):
        if item and len(item.strip()) >= 18:
            candidate_lines.append(item.strip())

    # Also scan raw lines that start with bullets or weak starters
    for raw_line in (raw_text or "").splitlines():
        cleaned = _clean_line(raw_line)
        if len(cleaned) < 20 or len(cleaned) > 260:
            continue
        if "@" in cleaned or "http" in cleaned.lower():
            continue
        if raw_line.lstrip().startswith(("•", "-", "*", "▪", "◦")) or any(
            pat.search(cleaned) for pat, _, _ in WEAK_STARTER_PATTERNS
        ):
            if cleaned not in candidate_lines:
                candidate_lines.append(cleaned)

    results = []
    seen = set()

    for line in candidate_lines:
        clean = _clean_line(line)
        norm = clean.lower()
        if norm in seen:
            continue

        reasons = []
        rewritten = clean
        matched_weak = False

        for pat, label, replacement in WEAK_STARTER_PATTERNS:
            if pat.search(clean):
                matched_weak = True
                reasons.append(f"Passive/weak starter ('{label}')")
                rewritten = pat.sub(replacement, clean, count=1).strip()
                break

        first_word = re.split(r"\s+", clean)[0].lower().strip(",.:;") if clean else ""
        has_strong_verb = first_word in STRONG_ACTION_VERBS
        has_metric = bool(METRIC_REGEX.search(clean))

        if not matched_weak and not has_strong_verb:
            # Check if it's a noun/project title line lacking an action verb
            reasons.append("Missing strong action verb opener")
            rewritten = f"Developed and delivered {rewritten[0].lower() + rewritten[1:]}" if len(rewritten) > 1 else rewritten

        if not has_metric:
            reasons.append("Lacks quantifiable impact/metrics")

        if not reasons:
            continue

        seen.add(norm)
        tools = _detect_tools_in_line(clean, candidate_skills)
        tool_hint = f" using {', '.join(tools)}" if tools else ""

        if not has_metric:
            rewritten = rewritten.rstrip(".")
            if tools:
                rewritten = f"{rewritten}, improving processing efficiency by [X%] across [N+] records."
            else:
                rewritten = f"{rewritten}{tool_hint}, achieving measurable [X%] improvement in delivery/accuracy."

        # Ensure capitalized first letter
        if rewritten:
            rewritten = rewritten[0].upper() + rewritten[1:]

        results.append(
            {
                "original": clean,
                "issues": reasons,
                "suggested_rewrite": rewritten,
                "severity": "High" if matched_weak and not has_metric else "Medium",
            }
        )
        if len(results) >= max_items:
            break

    return results
