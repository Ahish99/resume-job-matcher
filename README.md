# Resume & Job Match AI

An offline-first FastAPI web app that compares a resume PDF against a job description using TF-IDF cosine similarity and skill-gap extraction.

## Architecture

```mermaid
flowchart LR
    A[Resume PDF] --> B[PyMuPDF Extractor]
    C[Job Description] --> D[TF-IDF + Skill Matcher]
    B --> D
    D --> E[Match Score % + Skill Gaps]
```

## Tech Stack
- **Backend:** Python, FastAPI, Uvicorn
- **NLP / Matching:** Scikit-Learn (TF-IDF + Cosine Similarity), Regex Skill Extractor
- **PDF Parsing:** PyMuPDF (`fitz`)
- **Testing:** Pytest

## Quick Start

```bash
pip install -r requirements.txt
uvicorn app:app --reload
```

Open `http://127.0.0.1:8000` in your browser.

## Run Tests

```bash
pytest -q
```
