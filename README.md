# CareerPilot — AI-powered career & placement workspace

A simple full-stack student career platform built with Flask, SQLite, SQLAlchemy, HTML, CSS and JavaScript. It is designed to run locally in VS Code.

## Features

- Student registration, login and password hashing
- Student profile: college, degree, branch, graduation year, CGPA, skills and interests
- Assessment score log with create/delete and an average score on the dashboard
- Explainable career-path recommendations with match estimates and skill gaps
- Opportunity board with search and sample listings
- Application tracker with statuses: Interested, Applied, Assessment, Interview, Offer and Rejected
- JSON endpoint for career recommendations (`/api/recommendations`)
- Responsive, intentionally minimal interface

## Important about the “AI” recommendations

The included recommendation engine is a transparent, local rules-based baseline. It compares profile skills and interests against career-path skill sets. It does **not** call an external AI model and does not claim to be a validated aptitude test. This keeps the project runnable without API keys. The Antigravity prompt below asks the coding agent to optionally add an LLM provider behind a secure server-side integration.

## Run in VS Code

1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. Create and activate a virtual environment:

   **macOS / Linux**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

   **Windows PowerShell**
   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Copy `.env.example` to `.env` and set a unique `SECRET_KEY`.
6. Start the server:
   ```bash
   python app.py
   ```
7. Open http://127.0.0.1:5000 in your browser.

The SQLite database is created automatically on first run. Four clearly-labelled illustrative opportunity records are seeded automatically. Create your own account to use the platform.

## Database

SQLite is used by default (`sqlite:///careerpilot.db`). To use PostgreSQL later, set `DATABASE_URL` in `.env` to a PostgreSQL SQLAlchemy URL and install a compatible PostgreSQL driver such as `psycopg[binary]`.

## Suggested next production steps

- Add CSRF protection, rate limiting, email verification, password reset and stronger session/cookie settings.
- Add automated tests, migrations (Alembic/Flask-Migrate), logging and error monitoring.
- Add role-based admin access to create and moderate verified placement listings.
- Add resume upload with file type/size validation and private storage.
- Integrate a real AI provider only through backend routes; keep API keys in environment variables and disclose when generated recommendations are AI-assisted.
- Replace illustrative opportunity data with verified employer feeds or admin-reviewed listings.
- Add consent, retention and deletion controls for student data. Do not use CGPA or AI match scores as the sole basis for placement decisions.

## Project structure

```text
careerpilot_ai/
├── app.py
├── requirements.txt
├── .env.example
├── README.md
├── templates/
│   ├── base.html
│   ├── landing.html
│   ├── auth.html
│   ├── dashboard.html
│   ├── profile.html
│   ├── scores.html
│   ├── careers.html
│   ├── opportunities.html
│   └── applications.html
└── static/
    ├── css/style.css
    └── js/app.js
```

## Antigravity development prompt

Paste the following prompt into Antigravity after opening this project folder:

> Act as a senior full-stack engineer and product-minded AI engineer. Improve this existing CareerPilot codebase rather than replacing it with an unrelated starter template. CareerPilot is a student career guidance and campus-placement readiness platform. Keep the UI minimal, professional, accessible, responsive and fast: white/light-grey surfaces, restrained navy/blue accents, clear typography, no gradients, no excessive animations, no oversized decorative cards.
>
> First inspect the entire repository and run the application. Identify bugs and missing functionality before changing anything. Preserve the current Flask + SQLAlchemy architecture unless there is a compelling technical reason to change it. Do not remove working features.
>
> Build and verify these capabilities:
> 1. Secure authentication: password hashing, CSRF protection, validation, safe sessions, logout, and tests for protected routes.
> 2. Student profile: college, degree, branch, graduation year, CGPA, skills, interests, projects, certifications, preferred roles, preferred locations and work mode.
> 3. Academic and preparation tracker: semester-wise SGPA/CGPA, backlogs (optional/private), DSA/aptitude/technical/communication mock scores, trend charts, goals and weekly progress.
> 4. Career guidance: explainable recommendations based on skills, interests, projects and stated preferences. Show why a path is recommended, confidence/fit as an estimate, missing skills and a practical 30/60/90-day learning plan. Never present a score as a scientific aptitude result or guarantee.
> 5. AI assistant: add an optional provider abstraction for an LLM. Read the API key only from a server-side environment variable; never expose it to browser JavaScript or commit it. If no key exists, the app must continue working with the current local recommendation engine. Add clear AI-generated labels, safe prompt construction, input limits, error handling and a user-facing fallback.
> 6. Placement hub: searchable verified opportunities, eligibility details, company, role, location, work mode, package if supplied, deadline, source URL and last-verified timestamp. Clearly label seeded/demo records. Do not fabricate live jobs, salaries, company partnerships or deadlines.
> 7. Application CRM: save roles, status pipeline, deadlines, reminders, notes, interview rounds, outcomes and filters. Students can export their own data to CSV.
> 8. Resume and interview preparation: optional resume upload with file size/type checks and private storage; extract text safely; provide keyword feedback and role-specific interview practice. Never claim an ATS score is an actual employer ATS result.
> 9. Admin workflow: admin-only create/edit/archive opportunity listings, verify sources, and prevent ordinary students from changing shared listings.
> 10. Dashboard: show profile completeness, academic trend, preparation progress, career suggestions, upcoming deadlines and application funnel.
>
> Engineering requirements:
> - Use migrations for schema changes, environment-based configuration, clean separation of routes/services/models, input validation and consistent error handling.
> - Add automated tests for authentication, authorization, profile editing, score CRUD, recommendations, opportunity search and application status changes.
> - Add seed/demo data that is explicitly labelled as demo and never represented as live verified vacancies.
> - Keep secrets out of source control. Update `.env.example`, `.gitignore`, README setup instructions and deployment instructions.
> - Add database indexes where useful, pagination for lists, accessible labels, keyboard navigation and responsive layouts.
> - Before finishing, run tests, start the app, click through every major flow, fix console/server errors, and provide a concise list of changed files, setup commands and known limitations.
>
> Work incrementally. Do not merely describe code or output snippets: implement the changes in the repository and verify that the application runs end-to-end.

