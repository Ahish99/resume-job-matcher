from matcher import compute_match, extract_skills


def test_extract_skills():
    text = "Experienced in Python, SQL, Pandas, and FastAPI."
    skills = extract_skills(text)
    assert {"python", "sql", "pandas", "fastapi"}.issubset(skills)


def test_compute_match_high_overlap():
    resume = "MCA graduate skilled in Python, SQL, Pandas, Scikit-Learn, and FastAPI."
    jd = "Looking for a fresher with Python, SQL, Pandas, and FastAPI experience."
    result = compute_match(resume, jd)
    assert result.score_percent > 50.0
    assert "python" in result.matched_skills
    assert result.missing_skills == []


def test_compute_match_missing_skills():
    resume = "Python and SQL developer."
    jd = "Need Python, SQL, Docker, and AWS."
    result = compute_match(resume, jd)
    assert "docker" in result.missing_skills
    assert "aws" in result.missing_skills
