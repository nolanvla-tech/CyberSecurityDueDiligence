# CyberDueDiligence

When companies acquire other companies, they inherit their cyber risk. Breaches at acquired companies have derailed deals (e.g., Verizon-Yahoo). This platform standardizes the diligence.

CyberDueDiligence is an M&A cybersecurity due diligence platform for assessing a target company's cyber posture before close. Deal teams can register, add acquisition targets, run a NIST CSF-based assessment wizard, generate risk reports, export PDFs, and compare targets side by side.

## Features

- User registration, login, and logout using Django built-in auth
- Company target profiles with industry, revenue, headcount, location, website, and notes
- Multi-step assessment wizard with one domain per step
- Weighted scoring by domain and overall risk level
- Risk report with radar chart, score gauge, recommendations, and PDF export
- Healthcare/Pharma compliance flags for HIPAA and FDA 21 CFR Part 11
- Assessment comparison for 2-3 completed reports
- Enterprise Bootstrap 5 UI with responsive authenticated sidebar
- Render-ready PostgreSQL, WhiteNoise, Gunicorn, and environment configuration

## Screenshots

Place screenshots here after running locally:

- `docs/screenshots/landing.png`
- `docs/screenshots/dashboard.png`
- `docs/screenshots/wizard.png`
- `docs/screenshots/report.png`
- `docs/screenshots/compare.png`

## Tech Stack

- Python 3.11
- Django 5.x
- SQLite for local development
- PostgreSQL in production via `dj-database-url`
- Bootstrap 5 CDN
- Chart.js CDN
- WhiteNoise for static files
- Gunicorn for production serving
- python-decouple for environment variables
- ReportLab for PDF report generation
- Django built-in auth

## Local Setup

```bash
git clone <your-repo-url>
cd CyberSecurityWebsite
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_questions
python manage.py runserver
```

Then open `http://127.0.0.1:8000/`.

On macOS or Linux, activate the virtual environment with:

```bash
source .venv/bin/activate
```

## Environment Variables

Copy `.env.example` to `.env` for local development:

```bash
copy .env.example .env
```

For production, set:

- `SECRET_KEY`
- `DEBUG=False`
- `DATABASE_URL` to the Render PostgreSQL internal database URL
- `ALLOWED_HOSTS`
- `CSRF_TRUSTED_ORIGINS`

No secrets are hardcoded in the application.

## Deploy To Render

1. Push this project to GitHub.
2. In Render, create a new Blueprint from the repository.
3. Render reads `render.yaml`, creates the web service and PostgreSQL database, pins Python with `PYTHON_VERSION=3.11.9`, and injects `DATABASE_URL`.
4. The build runs `bash build.sh`, which installs dependencies, collects static files, applies migrations, and seeds the NIST CSF question bank.
5. The service starts with `gunicorn cyberduediligence.wsgi`.

## Frameworks Referenced

The assessment content is based on NIST Cybersecurity Framework v2.0 concepts and categories. SOC 2 is referenced as an evidence source for security, availability, confidentiality, processing integrity, and privacy controls. HIPAA is mapped for Healthcare/Pharma targets, with additional FDA 21 CFR Part 11 flags for electronic records and signatures.

## Scoring

- Yes = 1.0
- Partial = 0.5
- No = 0.0
- N/A = excluded

Domain score is the weighted average of answered question responses multiplied by 100. Overall score is the weighted average of domain scores.

Risk levels:

- Low: 85-100
- Medium: 70-84
- High: 50-69
- Critical: below 50

## Project Structure

```text
cyberduediligence/
├── manage.py
├── requirements.txt
├── Procfile
├── runtime.txt
├── build.sh
├── render.yaml
├── .env.example
├── .gitignore
├── README.md
├── cyberduediligence/
├── accounts/
├── assessments/
├── reports/
├── templates/
├── static/
└── fixtures/
```

## Roadmap

v2 will integrate an LLM agent to auto-summarize findings and suggest remediation playbooks.
