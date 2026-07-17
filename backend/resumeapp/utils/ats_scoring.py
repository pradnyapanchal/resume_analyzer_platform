"""
ats_scoring.py
---------------
Computes an ATS (Applicant Tracking System) style match score between a
resume and a job description, combining two signals:

1. Keyword overlap  (40% weight) — do the exact skills/tools in the JD
   appear in the resume? This mimics how real ATS keyword filters work.
2. Semantic similarity (60% weight) — via sentence embeddings, so a resume
   that says "built REST APIs" still scores well against a JD asking for
   "backend API development" even without exact word overlap.

Also returns structured feedback: matched keywords, missing keywords,
and short actionable tips.
"""
import re
from collections import Counter
from .embeddings import semantic_similarity

# Common resume/job-posting stopwords we don't want to treat as "skills"
STOPWORDS = {
    "the", "and", "for", "with", "a", "an", "in", "on", "to", "of", "is",
    "are", "as", "at", "by", "or", "be", "will", "we", "you", "your",
    "our", "this", "that", "have", "has", "from", "using", "use", "work",
    "experience", "years", "year", "team", "role", "job", "ability",
    "strong", "including", "etc", "must", "plus", "such",
}

WORD_RE = re.compile(r"[A-Za-z][A-Za-z0-9+.#/-]{1,}")


def _tokenize(text: str) -> list[str]:
    words = WORD_RE.findall(text.lower())
    return [w for w in words if w not in STOPWORDS and len(w) > 2]


def _top_keywords(text: str, n: int = 30) -> list[str]:
    counts = Counter(_tokenize(text))
    return [word for word, _ in counts.most_common(n)]


def score_resume(resume_text: str, job_description: str) -> dict:
    """
    Returns a dict:
        {
            "score": float (0-100),
            "keyword_score": float,
            "semantic_score": float,
            "matched_keywords": [...],
            "missing_keywords": [...],
            "tips": [...]
        }
    If job_description is empty, falls back to a general resume-quality
    heuristic (length, presence of key sections) instead of JD matching.
    """
    if not job_description or not job_description.strip():
        return _general_quality_score(resume_text)

    jd_keywords = set(_top_keywords(job_description, n=40))
    resume_tokens = set(_tokenize(resume_text))

    matched = sorted(jd_keywords & resume_tokens)
    missing = sorted(jd_keywords - resume_tokens)

    keyword_score = round((len(matched) / len(jd_keywords)) * 100, 2) if jd_keywords else 0.0
    sem_score = semantic_similarity(resume_text, job_description)

    final_score = round(keyword_score * 0.4 + sem_score * 0.6, 2)

    tips = _build_tips(final_score, missing)

    return {
        "score": final_score,
        "keyword_score": keyword_score,
        "semantic_score": sem_score,
        "matched_keywords": matched[:25],
        "missing_keywords": missing[:25],
        "tips": tips,
    }


def _general_quality_score(resume_text: str) -> dict:
    """Fallback scoring when no job description is supplied."""
    word_count = len(resume_text.split())
    sections = ["experience", "education", "skills", "project", "summary"]
    found_sections = [s for s in sections if s in resume_text.lower()]

    length_score = 100 if 300 <= word_count <= 1200 else 60
    section_score = round((len(found_sections) / len(sections)) * 100, 2)
    final_score = round(length_score * 0.4 + section_score * 0.6, 2)

    tips = []
    if word_count < 300:
        tips.append("Your resume looks short — consider adding more detail on projects and achievements.")
    if word_count > 1200:
        tips.append("Your resume is quite long — aim for 1-2 pages by trimming less relevant details.")
    missing_sections = [s for s in sections if s not in found_sections]
    if missing_sections:
        tips.append(f"Consider adding clear sections for: {', '.join(missing_sections)}.")
    if not tips:
        tips.append("Good structure! Paste a job description to get a targeted match score.")

    return {
        "score": final_score,
        "keyword_score": None,
        "semantic_score": None,
        "matched_keywords": found_sections,
        "missing_keywords": missing_sections,
        "tips": tips,
    }


def _build_tips(score: float, missing_keywords: list[str]) -> list[str]:
    tips = []
    if score < 50:
        tips.append("Low match — tailor your resume to include more of the job's key terms and required skills.")
    elif score < 75:
        tips.append("Decent match — add a few more of the missing keywords where truthful and relevant.")
    else:
        tips.append("Strong match! Your resume aligns well with this job description.")

    if missing_keywords:
        preview = ", ".join(missing_keywords[:8])
        tips.append(f"Consider mentioning (if applicable): {preview}.")

    tips.append("Use quantifiable achievements (numbers, %, $) instead of just responsibilities.")
    return tips
