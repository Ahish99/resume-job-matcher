from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse
import tempfile
import os
from matcher import extract_text_from_pdf, compute_match

app = FastAPI(title="Resume & Job Match AI")

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Resume & Job Match AI</title>
  <style>
    body { font-family: system-ui, -apple-system, sans-serif; background: #0f172a; color: #e2e8f0; margin: 0; padding: 2rem; }
    .container { max-width: 780px; margin: 0 auto; background: #1e293b; padding: 2rem; border-radius: 12px; box-shadow: 0 10px 30px rgba(0,0,0,0.3); }
    h1 { margin-top: 0; color: #38bdf8; }
    label { display: block; margin: 1rem 0 0.4rem; font-weight: 600; }
    textarea, input[type="file"] { width: 100%; padding: 0.75rem; border-radius: 8px; border: 1px solid #334155; background: #0f172a; color: #e2e8f0; box-sizing: border-box; }
    button { margin-top: 1.25rem; background: #38bdf8; color: #0f172a; border: none; padding: 0.75rem 1.5rem; border-radius: 8px; font-weight: 700; cursor: pointer; }
    button:hover { background: #7dd3fc; }
    .result { margin-top: 1.5rem; padding: 1.25rem; background: #0f172a; border-radius: 8px; display: none; }
    .tag { display: inline-block; padding: 0.25rem 0.6rem; margin: 0.2rem; border-radius: 999px; font-size: 0.85rem; }
    .match { background: #065f46; color: #a7f3d0; }
    .miss { background: #7f1d1d; color: #fecaca; }
  </style>
</head>
<body>
  <div class="container">
    <h1>Resume & Job Match AI</h1>
    <p>Upload your resume PDF and paste a job description to see your match score and skill gaps.</p>
    <form id="matchForm">
      <label for="resume">Resume (PDF)</label>
      <input type="file" id="resume" name="resume" accept=".pdf" required />
      <label for="jd">Job Description</label>
      <textarea id="jd" name="jd" rows="6" placeholder="Paste the job description here..." required></textarea>
      <button type="submit">Analyze Match</button>
    </form>
    <div id="result" class="result"></div>
  </div>
  <script>
    document.getElementById('matchForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      const formData = new FormData(e.target);
      const res = await fetch('/analyze', { method: 'POST', body: formData });
      const data = await res.json();
      const div = document.getElementById('result');
      div.style.display = 'block';
      div.innerHTML = `
        <h2>Match Score: ${data.score_percent}%</h2>
        <p><strong>Matched Skills:</strong><br/>${data.matched_skills.map(s => `<span class="tag match">${s}</span>`).join('') || 'None'}</p>
        <p><strong>Missing Skills:</strong><br/>${data.missing_skills.map(s => `<span class="tag miss">${s}</span>`).join('') || 'None'}</p>
      `;
    });
  </script>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
def home():
    return HTML_PAGE


@app.post("/analyze")
async def analyze(resume: UploadFile = File(...), jd: str = Form(...)):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
        tmp.write(await resume.read())
        tmp_path = tmp.name
    try:
        resume_text = extract_text_from_pdf(tmp_path)
        result = compute_match(resume_text, jd)
        return {
            "score_percent": result.score_percent,
            "matched_skills": result.matched_skills,
            "missing_skills": result.missing_skills,
            "resume_word_count": result.resume_word_count,
            "jd_word_count": result.jd_word_count,
        }
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
