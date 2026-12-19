import re
from dataclasses import dataclass
from typing import List, Set, Tuple
import fitz
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

COMMON_SKILLS = {
    "python", "sql", "r", "java", "javascript", "typescript", "html", "css",
    "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "keras",
    "power bi", "tableau", "excel", "matplotlib", "seaborn", "plotly",
    "fastapi", "flask", "django", "react", "node.js", "git", "github",
    "docker", "aws", "azure", "gcp", "linux", "sqlite", "postgresql",
    "mysql", "mongodb", "machine learning", "deep learning", "nlp", "llm",
    "rag", "langchain", "rest api", "etl", "data analysis", "eda",
    "reportlab", "tkinter", "jupyter", "spark", "airflow"
}


@dataclass
class MatchResult:
    score_percent: float
    matched_skills: List[str]
    missing_skills: List[str]
    resume_word_count: int
    jd_word_count: int


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract plain text from all pages of a PDF file."""
    doc = fitz.open(pdf_path)
    pages = [page.get_text("text") for page in doc]
    return "\n".join(pages).strip()


def extract_skills(text: str) -> Set[str]:
    """Find known technical skills present in text (case-insensitive)."""
    lowered = text.lower()
    found = set()
    for skill in COMMON_SKILLS:
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
        if re.search(pattern, lowered):
            found.add(skill)
    return found


def compute_match(resume_text: str, jd_text: str) -> MatchResult:
    """Compute TF-IDF cosine similarity and skill-gap breakdown."""
    if not resume_text.strip() or not jd_text.strip():
        return MatchResult(0.0, [], [], 0, 0)

    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    matrix = vectorizer.fit_transform([resume_text, jd_text])
    sim = float(cosine_similarity(matrix[0:1], matrix[1:2])[0][0])

    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(jd_text)

    matched = sorted(resume_skills & jd_skills)
    missing = sorted(jd_skills - resume_skills)

    # Blend TF-IDF similarity (60%) and skill overlap (40%) when JD has skills
    if jd_skills:
        skill_ratio = len(matched) / len(jd_skills)
        blended = (0.6 * sim) + (0.4 * skill_ratio)
    else:
        blended = sim

    return MatchResult(
        score_percent=round(min(blended * 100.0, 100.0), 1),
        matched_skills=matched,
        missing_skills=missing,
        resume_word_count=len(resume_text.split()),
        jd_word_count=len(jd_text.split()),
    )
