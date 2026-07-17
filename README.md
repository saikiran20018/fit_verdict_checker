# Fit Verdict Checker

Compares a candidate's resume against a job description and returns a fit
verdict — **Qualified / Almost There / Not Yet** — plus three concise
supporting reasons.

## Stack

- **Backend:** Django + Django REST Framework
- **AI:** Google Gemini API (optional — free tier, no credit card)
- **Frontend:** HTML / CSS / vanilla JavaScript (no build step)
- **Fallback:** if no API key is set, a local keyword-matching heuristic
  generates the verdict and reasons instead, so the app works with zero
  setup.

## How it works

1. User pastes resume text and job description text.
2. On "Get verdict", the frontend POSTs both to `/api/verdict/`.
3. If `GEMINI_API_KEY` is set, the backend asks Gemini to return a verdict
   and three reasons as JSON.
4. If no key is set, a local heuristic computes skill overlap % and derives
   the verdict (≥80% → Qualified, 40–79% → Almost There, <40% → Not Yet)
   plus reasons built from matched/missing skills.
5. The frontend renders a colored verdict badge and a reasons list.

## Setup

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# optionally add GEMINI_API_KEY in .env — leave blank to use the local fallback

python manage.py migrate
python manage.py runserver
```

Visit **http://127.0.0.1:8000/**.

## API

**POST** `/api/verdict/`

Request:
```json
{
  "resume_text": "React\nJavaScript\nTypeScript\nRedux\nHTML\nCSS",
  "jd_text": "React\nTypeScript\nRedux\nAWS\nDocker"
}
```

Response:
```json
{
  "verdict": "Almost There",
  "reasons": [
    "Strong experience in React, TypeScript, Redux.",
    "Good match for several of the required technologies.",
    "Missing experience with AWS, Docker."
  ]
}
```

## Project structure

```
fit_verdict_checker/
├── manage.py
├── requirements.txt
├── .env.example
├── fitverdict/           # Django project config
├── verdict/              # Django app: verdict generation logic
│   ├── views.py
│   ├── utils.py           # Gemini call + local fallback heuristic
│   └── urls.py
├── templates/index.html
└── static/
    ├── css/style.css
    └── js/script.js
```
