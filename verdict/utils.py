"""
Core logic for the Fit Verdict Checker.

generate_fit_verdict() sends the resume text and JD text to Gemini, asking it
to return a verdict (Qualified / Almost There / Not Yet) plus three concise
supporting reasons.

If no GEMINI_API_KEY is configured, it automatically falls back to a local,
keyword-based heuristic (COMMON_SKILLS below) so the app still works fully
without any API key while you develop and test.
"""

import json
import re
import requests
from django.conf import settings

GEMINI_MODEL = "gemini-flash-latest"
GEMINI_API_URL = (
    f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
)

VALID_VERDICTS = ["Qualified", "Almost There", "Not Yet"]

# Used only by the local fallback (no API key required).
COMMON_SKILLS = [
    "Python", "Java", "JavaScript", "TypeScript", "C#", "C++", "C", "Go", "Rust",
    "PHP", "Ruby", "Swift", "Kotlin", "R", "Scala",
    "Django", "Django REST Framework", "Flask", "FastAPI", "Spring", "Spring Boot",
    "React", "Angular", "Vue", "Redux", "Next.js", "Node.js", "Express",
    "HTML", "CSS", "Bootstrap", "Tailwind CSS", "Sass",
    "MySQL", "PostgreSQL", "MongoDB", "SQLite", "Redis", "SQL", "NoSQL",
    "REST API", "GraphQL", "gRPC",
    "Git", "GitHub", "GitLab", "Docker", "Kubernetes", "CI/CD", "Jenkins",
    "AWS", "Azure", "GCP", "Terraform", "Linux",
    "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch", "Scikit-learn",
    "Pandas", "NumPy", "Data Analysis", "NLP",
    "Figma", "UI/UX", "Wireframing", "Responsive Web Design",
    "Agile", "Scrum", "JIRA", "Postman",
]


def _extract_skills_locally(text: str) -> list:
    found = []
    for skill in COMMON_SKILLS:
        pattern = r"(?<![\w.+#-])" + re.escape(skill) + r"(?![\w.+#-])"
        if re.search(pattern, text, re.IGNORECASE):
            found.append(skill)
    return found


def _build_prompt(resume_text: str, jd_text: str) -> str:
    return f"""You are an experienced technical recruiter evaluating a candidate's fit for a role.

RESUME:
\"\"\"
{resume_text}
\"\"\"

JOB DESCRIPTION:
\"\"\"
{jd_text}
\"\"\"

Compare the resume against the job description and decide a fit verdict.
The verdict MUST be exactly one of: "Qualified", "Almost There", "Not Yet".

Also give exactly three short, concrete reasons supporting the verdict —
mention specific skills/technologies from the resume and JD where relevant
(what matches well, what's missing, how strong the overlap is).

Respond with ONLY a raw JSON object, no markdown fences, no preamble, in
exactly this shape:
{{"verdict": "Almost There", "reasons": ["reason 1", "reason 2", "reason 3"]}}"""


def _call_gemini(prompt: str) -> str:
    api_key = settings.GEMINI_API_KEY
    headers = {"content-type": "application/json"}
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.3, "maxOutputTokens": 500},
    }

    response = requests.post(
        f"{GEMINI_API_URL}?key={api_key}",
        headers=headers,
        json=payload,
        timeout=30,
    )
    response.raise_for_status()
    data = response.json()

    candidates = data.get("candidates", [])
    if not candidates:
        raise ValueError("Gemini returned no response candidates.")

    parts = candidates[0].get("content", {}).get("parts", [])
    text = "".join(part.get("text", "") for part in parts)
    return text.strip()


def _parse_verdict_json(raw_text: str) -> dict:
    cleaned = raw_text.replace("```json", "").replace("```", "").strip()
    parsed = json.loads(cleaned)

    verdict = parsed.get("verdict", "").strip()
    if verdict not in VALID_VERDICTS:
        raise ValueError(f"Model returned an unrecognized verdict: {verdict!r}")

    reasons = parsed.get("reasons", []) or []
    return {"verdict": verdict, "reasons": reasons[:3]}


def _generate_verdict_locally(resume_text: str, jd_text: str) -> dict:
    resume_skills = _extract_skills_locally(resume_text)
    jd_skills = _extract_skills_locally(jd_text)

    resume_lookup = {s.lower() for s in resume_skills}
    matched = [s for s in jd_skills if s.lower() in resume_lookup]
    missing = [s for s in jd_skills if s.lower() not in resume_lookup]

    percent = (len(matched) / len(jd_skills)) * 100 if jd_skills else 0

    if percent >= 80:
        verdict = "Qualified"
    elif percent >= 40:
        verdict = "Almost There"
    else:
        verdict = "Not Yet"

    reasons = []
    if matched:
        reasons.append(f"Strong experience in {', '.join(matched)}.")
    else:
        reasons.append("No significant overlap found with the required skills.")

    if percent >= 80:
        reasons.append("Covers nearly all the required technologies for this role.")
    elif percent >= 40:
        reasons.append("Good match for several of the required technologies.")
    else:
        reasons.append("Limited overlap with the core requirements of this role.")

    if missing:
        reasons.append(f"Missing experience with {', '.join(missing)}.")
    else:
        reasons.append("No major skill gaps identified against the job description.")

    return {"verdict": verdict, "reasons": reasons[:3]}


def generate_fit_verdict(resume_text: str, jd_text: str) -> dict:
    if settings.GEMINI_API_KEY:
        prompt = _build_prompt(resume_text, jd_text)
        raw_text = _call_gemini(prompt)
        return _parse_verdict_json(raw_text)
    return _generate_verdict_locally(resume_text, jd_text)
