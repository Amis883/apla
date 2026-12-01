"""Fixed sample data for the public demo. No AI call, no database, no cost.

The person and company below are fictional. The resume and cover letter were written
by hand to show the style the real AI is instructed to produce.
"""
from .standards import STANDARDS

PROFILE = {
    "name": "Mina Rahimi",
    "headline": "Frontend Engineer",
    "profession": "Software engineering",
    "seniority": "Mid-level",
    "location": "Berlin, Germany",
    "contact": {"email": "mina.rahimi@example.com", "phone": None, "links": ["github.com/example-mina"]},
    "summary": "Frontend engineer with five years of React and TypeScript work on e-commerce and fintech products.",
    "skills": ["React", "TypeScript", "Next.js", "State management", "REST & WebSocket APIs", "Jest",
               "Accessibility (WCAG)", "Performance profiling", "Figma handoff", "Node.js"],
    "experience": [
        {"company": "Brightcart (fictional)", "role": "Frontend Engineer", "start": "2022", "end": "present",
         "location": "Berlin", "bullets": ["Cut checkout bundle size by 38% by splitting payment widgets",
                                           "Led the migration of 120k lines from JavaScript to TypeScript"]},
        {"company": "Coinlane (fictional)", "role": "Software Engineer", "start": "2020", "end": "2022",
         "location": "Remote", "bullets": ["Built a real-time trading dashboard on WebSocket streams",
                                           "Fixed UI freezes by separating live price state from portfolio state"]},
    ],
    "education": [{"school": "TU Berlin (example)", "degree": "BSc Computer Science", "start": "2016", "end": "2020"}],
    "projects": [],
    "achievements": ["Speaker at a local React meetup", "Mentored two junior developers"],
    "certifications": [],
    "languages": ["English (C1)", "German (B2)"],
    "voice": {"tone": ["direct", "concrete", "calm"], "notes": "Open to relocation. Can start immediately."},
}

JOB_TEXT = (
    "Frontend Engineer (m/w/d) at Northwind Payments GmbH, Berlin.\n"
    "We build the web app that 40,000 small businesses use to get paid. You will own features end to end in "
    "React and TypeScript, work closely with design and backend, and keep the app fast and accessible.\n"
    "Must have: React, TypeScript, testing, API integration. Nice to have: Kotlin, payments domain experience."
)

JOB = {"title": "Frontend Engineer", "company": "Northwind Payments GmbH (fictional)", "country_code": "DE",
       "country_name": "Germany", "city": "Berlin", "language": "en", "seniority": "Mid-level",
       "required_skills": ["React", "TypeScript", "Testing", "API integration"],
       "preferred_skills": ["Kotlin", "Payments domain"], "keywords": ["small businesses", "accessibility"],
       "confidence": "high"}

RESUME = {
    "language": "en",
    "name": PROFILE["name"],
    "headline": "Frontend Engineer · React & TypeScript",
    "contact": {"email": "mina.rahimi@example.com", "phone": None, "location": "Berlin", "links": ["github.com/example-mina"]},
    "summary": "Frontend engineer with five years of React and TypeScript in e-commerce and fintech. I care about "
               "fast, accessible screens and code the next developer can change safely.",
    "skills": ["React", "TypeScript", "Jest", "REST & WebSocket APIs", "Accessibility (WCAG)", "Performance profiling", "Next.js"],
    "experience": [
        {"company": "Brightcart (fictional)", "role": "Frontend Engineer", "dates": "2022 – present", "location": "Berlin",
         "bullets": ["Cut checkout bundle size by 38% by splitting payment widgets and loading them on demand",
                     "Led the TypeScript migration of 120k lines, module by module, without pausing feature work"]},
        {"company": "Coinlane (fictional)", "role": "Software Engineer", "dates": "2020 – 2022", "location": "Remote",
         "bullets": ["Built a real-time trading dashboard on WebSocket streams",
                     "Removed UI freezes by separating fast-changing price state from stable portfolio state"]},
    ],
    "education": [{"school": "TU Berlin (example)", "degree": "BSc Computer Science", "dates": "2016 – 2020"}],
    "extras": {"languages": ["English (C1)", "German (B2)"], "certifications": []},
    "cover_letter": {
        "subject": "Application: Frontend Engineer",
        "salutation": "Dear Northwind Payments team,",
        "body": (
            "Your web app is how 40,000 small businesses get paid, so a slow or confusing screen is not a design "
            "detail for them. It is a late payment. That is the kind of frontend work I want to do next.\n\n"
            "At Brightcart I owned the checkout. The bundle had grown until mobile users waited too long for the "
            "payment step, so I split the payment widgets and loaded them only when needed. The bundle shrank by 38%. "
            "Before that, at Coinlane, our trading dashboard froze under live data. I separated live prices from the "
            "stable portfolio state, so each update only touched the part of the screen that changed.\n\n"
            "I have not worked with Kotlin or in payments before. The closest experience I have is handling money "
            "flows in checkout and live financial data at Coinlane, and I learned TypeScript deeply by leading a "
            "120k line migration.\n\n"
            "I can start immediately and I am based in Berlin. I would bring careful, measurable frontend work to the "
            "screens your customers depend on."
        ),
        "closing": "Kind regards",
    },
    "gaps": ["Kotlin", "Payments domain experience"],
}


def sample() -> dict:
    code = "DE"
    return {"profile": PROFILE, "source_count": 3, "job_text": JOB_TEXT,
            "generation": {"id": "demo", "job": JOB, "country_code": code, "standard": STANDARDS[code],
                           "resume": RESUME, "formats": ["docx", "pdf", "tex"]}}
