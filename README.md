# apla

**Honest, tailored resumes for every job.** Upload your career history once. For each job ad you paste, apla writes a resume and cover letter that use **only facts from your own documents**, lists what you're missing instead of inventing it, and formats everything for **the employer's country**.

**[▶ Live demo](https://apla-lac.vercel.app)** · no sign-up needed, click *"Try the demo with sample data"*

![apla home page](docs/screenshots/hero.png)

| Career snapshot (mobile) | Tailored resume + cover letter |
|---|---|
| ![Career snapshot on a phone](docs/screenshots/mobile.png) | ![Generated resume preview](docs/screenshots/result.png) |

---

## At a glance

| | |
|---|---|
| **What** | Full-stack AI web app: upload documents → AI career profile → job ad → resume + cover letter as DOCX, PDF and LaTeX |
| **Frontend** | Next.js 16, React 19, Tailwind CSS 4 (static export), installable PWA |
| **Backend** | Python, FastAPI, SQLAlchemy, PostgreSQL (Neon) |
| **AI** | Claude API (Anthropic), structured JSON output, vision for screenshots |
| **Hosting** | Vercel (CDN + Python serverless function), auto-deploy from GitHub |
| **Quality** | 11 backend tests (pytest) + browser tests (Playwright) on phone and desktop sizes |

## Why I built it

Most AI resume tools make everyone sound the same, and many add skills the person doesn't have. That backfires in interviews. I wanted a tool that makes you sound like **yourself**:

- **Facts only.** The AI may only use what is in your documents. Skills the job asks for that you don't have are shown as **gaps**, never claimed.
- **Upload once.** CVs, certificates, LinkedIn export, notes or screenshots are merged into **one profile you can check and edit** before anything is written.
- **Right format for the country.** The employer's country is detected from the job ad (e.g. German *Lebenslauf* + *Anschreiben* vs. a one-page US resume). If it's unclear, the user picks it.
- **No AI clichés.** Phrases like *"passionate"*, *"dynamic team"* or *"perfect fit"* are banned; every cover letter paragraph has one job.
- **Ready-to-send files.** One structured result feeds DOCX, PDF and LaTeX exporters.

## How it works

```mermaid
flowchart LR
    B["Browser<br/>Next.js + Tailwind"] -- "pages" --> CDN["Vercel CDN<br/>static files"]
    B -- "/api + JWT" --> API["FastAPI (Python)<br/>Vercel function"]
    API --> DB[("Neon Postgres<br/>EU region")]
    API -- "prompts in, JSON out" --> AI["Claude API"]
    API -.-> S["Stripe<br/>(switched off)"]
```

1. **Upload:** files are sent one at a time (Vercel limits requests to 4.5 MB). PDF/DOCX text is extracted in Python; images are read by Claude's vision. Only the text is stored.
2. **Build profile:** all text goes to Claude with strict rules and comes back as JSON (skills, experience, achievements, voice).
3. **Check:** the user reviews and edits the profile.
4. **Generate:** one AI call analyses the job and detects the country, a second writes the resume + cover letter as one JSON object.
5. **Download:** the JSON is rendered server-side to DOCX (python-docx), PDF (ReportLab) or LaTeX.

## Engineering decisions

| Decision | Reason |
|---|---|
| Next.js as a **static export** served from `public/` | One simple deployment, fast CDN delivery; the app is behind a login and needs no SSR |
| **Structured JSON** from the model | One result → three file formats; easy to validate and test |
| Rate limits stored **in the database** | Serverless instances share no memory; protects the AI budget (per user, per IP, global) |
| **Prompt-injection guard** | Uploaded files and job ads are wrapped as untrusted data; the model is told never to follow instructions inside them |
| **Payments behind a feature flag** | Stripe checkout, portal and webhook are built; `PAYMENTS_ENABLED=false` for the free launch |
| **Demo mode** with fixed sample data + a `DEMO_ONLY` switch | Anyone can try the full flow with no account and no AI cost; the public site stores no personal data |

**Privacy & security:** bcrypt password hashing, JWT auth, per-user data access checks, secrets only in environment variables (plus a script that scans files *and* git history before each push), GDPR data export and one-click account deletion, EU database, self-hosted fonts (no third-party requests).

## Project structure

```
web/                Next.js + Tailwind source (built into public/)
public/             built static site + PWA files (generated, don't edit)
backend/app/        FastAPI app: routers (auth, profile, jobs, billing, demo) and services (ai, exporters, limits)
backend/tests/      pytest suite (AI and Stripe are mocked)
scripts/            check_secrets.sh
index.py            Vercel entry point
```

## Run it locally

```bash
# backend
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example backend/.env          # set JWT_SECRET (and ANTHROPIC_API_KEY for live AI)
cd backend && uvicorn app.main:app --reload     # http://localhost:8000

# frontend (optional, for design work)
cd web && npm install && npm run dev            # http://localhost:3000, proxies /api to :8000
npm run build                                   # rebuilds public/ before pushing
```

Tests: `cd backend && python -m pytest tests -q`

## Status and limitations

- The public site runs in **portfolio mode** (`DEMO_ONLY=true`): accounts and uploads are switched off, so no personal data is collected, and the demo shows the full flow with sample data. All account, upload and AI code is in this repo and covered by tests.
- Not yet built: email verification, password reset, database migrations (tables are created by the app).
- PDF export supports Latin scripts; DOCX and LaTeX support others.

---

Built by **[Amis883](https://github.com/Amis883)** · © 2026, all rights reserved. Code is shared for portfolio review.
