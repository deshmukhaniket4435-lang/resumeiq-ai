"""Structured PDF Report Generator using ReportLab."""
import io
from datetime import datetime, timezone
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def generate_analysis_pdf(resume, analysis_dict: dict, recommendations: list[dict], course_recs: list[dict]) -> io.BytesIO:
    """Build a structured ResumeIQ PDF evaluation report in memory."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        rightMargin=0.6 * inch,
        leftMargin=0.6 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch,
        title="ResumeIQ AI Analysis Report",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ResumeIQTitle",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=colors.HexColor("#4338ca"),
        spaceAfter=6,
    )
    h2_style = ParagraphStyle(
        "ResumeIQH2",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=colors.HexColor("#1e293b"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "ResumeIQBody",
        parent=styles["BodyText"],
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#334155"),
    )
    muted_style = ParagraphStyle(
        "ResumeIQMuted",
        parent=styles["BodyText"],
        fontSize=8.5,
        leading=11,
        textColor=colors.HexColor("#64748b"),
    )

    parsed = resume.parsed_data if resume else {}
    candidate_name = escape(str(parsed.get("full_name") or "Candidate (Name not detected in document)"))
    candidate_email = escape(str(parsed.get("email") or "Not detected"))
    filename = escape(str(resume.original_filename if resume else "Resume Document"))

    story = []
    story.append(Paragraph("ResumeIQ — AI Resume Analysis Report", title_style))
    story.append(
        Paragraph(
            f"<b>Candidate:</b> {candidate_name} &nbsp;|&nbsp; <b>Email:</b> {candidate_email} &nbsp;|&nbsp; "
            f"<b>File:</b> {filename}<br/>"
            f"<b>Generated:</b> {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
            muted_style,
        )
    )
    story.append(Spacer(1, 10))

    # Score Summary Table
    story.append(
        Paragraph(
            f"<b>Estimated Overall Resume Score: {analysis_dict.get('overall_score', 0)} / 100</b>",
            ParagraphStyle("ScoreBanner", parent=styles["Heading2"], textColor=colors.HexColor("#4f46e5"), fontSize=13),
        )
    )
    story.append(Paragraph(escape(str(analysis_dict.get("score_disclaimer", ""))), muted_style))
    story.append(Spacer(1, 8))

    score_rows = [
        ["Evaluation Dimension", "Score (0–100)"],
        ["Technical Skills Score", f"{analysis_dict.get('technical_skills_score', 0)}"],
        ["Education Score", f"{analysis_dict.get('education_score', 0)}"],
        ["Project Score", f"{analysis_dict.get('project_score', 0)}"],
        ["Experience Score", f"{analysis_dict.get('experience_score', 0)}"],
    ]
    score_table = Table(score_rows, colWidths=[3.8 * inch, 2.8 * inch])
    score_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4f46e5")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f8fafc"), colors.white]),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(score_table)
    story.append(Spacer(1, 10))

    # Skills
    tech_skills = [escape(str(s)) for s in analysis_dict.get("technical_skills", [])]
    soft_skills = [escape(str(s)) for s in analysis_dict.get("soft_skills", [])]
    missing_skills = [escape(str(s)) for s in analysis_dict.get("missing_skills", [])]

    story.append(Paragraph("Detected &amp; Missing Skills", h2_style))
    story.append(Paragraph(f"<b>Technical Skills ({len(tech_skills)}):</b> {', '.join(tech_skills) or 'None detected'}", body_style))
    story.append(Spacer(1, 3))
    story.append(Paragraph(f"<b>Soft Skills ({len(soft_skills)}):</b> {', '.join(soft_skills) or 'None detected'}", body_style))
    story.append(Spacer(1, 3))
    story.append(Paragraph(f"<b>Missing High-Demand Skills:</b> {', '.join(missing_skills) or 'None'}", body_style))

    # Strengths & Suggestions
    story.append(Paragraph("Key Strengths", h2_style))
    for s in analysis_dict.get("strengths", []):
        story.append(Paragraph(f"• {escape(str(s))}", body_style))

    story.append(Paragraph("Weaknesses &amp; Improvement Suggestions", h2_style))
    for w in analysis_dict.get("weaknesses", [])[:4]:
        story.append(Paragraph(f"• [Gap] {escape(str(w))}", body_style))
    for tip in analysis_dict.get("suggestions", [])[:5]:
        story.append(Paragraph(f"• [Tip] {escape(str(tip))}", body_style))

    # Top Job Matches
    if recommendations:
        story.append(Paragraph("Top Job Matches (Sample Dataset)", h2_style))
        job_rows = [["Job Title", "Category", "Compatibility", "Matched Skills"]]
        for rec in recommendations[:5]:
            job = rec.get("job") or {}
            job_rows.append(
                [
                    job.get("title", "Role"),
                    job.get("category", ""),
                    f"{rec.get('compatibility_score', 0)}%",
                    ", ".join((rec.get("matching_skills") or [])[:4]),
                ]
            )
        job_table = Table(job_rows, colWidths=[2.1 * inch, 1.5 * inch, 1.0 * inch, 2.0 * inch])
        job_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#334155")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor("#f8fafc"), colors.white]),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                    ("PADDING", (0, 0), (-1, -1), 5),
                ]
            )
        )
        story.append(job_table)

    # Recommended Courses
    if course_recs:
        story.append(Paragraph("Recommended Coursera Courses", h2_style))
        for c_item in course_recs[:5]:
            c = c_item.get("course") or c_item
            rating = f" | Rating: {c.get('rating')}" if c.get("rating") else ""
            lvl = f" | Level: {c.get('level')}" if c.get("level") else ""
            story.append(
                Paragraph(
                    f"• <b>{escape(str(c.get('title', '')))}</b> ({escape(str(c.get('organization', '')))}{escape(lvl)}{escape(rating)}) — {escape(str(c_item.get('reason', '')))}",
                    body_style,
                )
            )

    doc.build(story)
    buf.seek(0)
    return buf
