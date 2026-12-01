import io
import os
import tempfile

os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/t.db"
os.environ["JWT_SECRET"] = "test-secret"
os.environ["STRIPE_SECRET_KEY"] = "sk_test_x"
os.environ["STRIPE_WEBHOOK_SECRET"] = "whsec_x"
os.environ["STRIPE_PRICE_PRO"] = "price_pro"
os.environ["STRIPE_PRICE_ELITE"] = "price_elite"
os.environ["SIGNUPS_PER_IP_PER_HOUR"] = "1000"
os.environ["DAILY_RESUMES_PER_USER"] = "100"

import stripe  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.db import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402
from app.models import User  # noqa: E402
from app.config import settings  # noqa: E402
from app.services import ai  # noqa: E402

PROFILE = {"name": "Test User", "headline": "Frontend Dev", "skills": ["React", "TypeScript"],
           "experience": [{"company": "Acme", "role": "Dev", "bullets": ["Built X & Y_Z 100%"]}]}
JOB = {"title": "FE Dev", "company": "Foo GmbH", "country_code": "DE", "country_name": "Germany", "language": "de"}
RESUME = {"name": "Test User", "headline": "Frontend Dev", "contact": {"email": "t@x.de"}, "summary": "S <b>&</b>",
          "skills": ["React"], "experience": [{"company": "Acme", "role": "Dev", "dates": "2020-2024",
                                               "bullets": ["Built X & Y_Z 100% $5 #1"]}],
          "education": [{"school": "TUM", "degree": "BSc", "dates": "2019"}], "extras": {"languages": ["EN"]},
          "cover_letter": {"subject": "Bewerbung als FE Dev", "salutation": "Sehr geehrte Damen und Herren,", "body": "Para one & 100%.\n\nPara two.", "closing": "Mit freundlichen Grüßen"}, "gaps": ["Vue"]}

ai.build_profile = lambda docs: PROFILE
ai.analyze_job = lambda text=None, image=None: dict(JOB)
ai.generate_resume = lambda p, j, s: dict(RESUME)
ai.transcribe_image = lambda d, m: "text from image"

c = TestClient(app)


def signup(email):
    r = c.post("/api/auth/register", json={"email": email, "password": "password123"})
    assert r.status_code == 201, r.text
    return {"Authorization": "Bearer " + r.json()["token"]}


def test_full_flow_and_plans(monkeypatch):
    monkeypatch.setattr(settings, "payments_enabled", True)
    assert c.get("/api/me").status_code == 401
    assert c.post("/api/auth/register", json={"email": "bad", "password": "x"}).status_code == 422
    h = signup("a@x.com")
    assert c.post("/api/auth/register", json={"email": "A@x.com", "password": "password123"}).status_code == 409
    assert c.post("/api/auth/login", json={"email": "a@x.com", "password": "wrongpass1"}).status_code == 401
    assert c.get("/api/me", headers=h).json()["has_profile"] is False

    assert c.post("/api/generate", headers=h, data={"job_text": "x" * 50}).status_code == 400  # no profile
    r = c.post("/api/documents", headers=h, files=[("files", ("cv.txt", io.BytesIO(b"I am a dev"), "text/plain"))])
    assert r.status_code == 200, r.text
    assert c.post("/api/documents", headers=h, files=[("files", ("x.exe", io.BytesIO(b"x"), "a/b"))]).status_code == 415
    assert c.post("/api/profile/build", headers=h).json()["profile"]["name"] == "Test User"
    assert c.put("/api/profile", headers=h, json={"skills": ["React", " Vue ", ""]}).json()["profile"]["skills"] == ["React", "Vue"]

    r = c.post("/api/generate", headers=h, data={"job_text": "Frontend developer in Berlin " * 3})
    j = r.json()
    assert r.status_code == 200 and j["country_code"] == "DE" and j["resume"]["cover_letter"] is None  # free: no cover letter
    gid = j["id"]
    # free plan: pdf only
    pdf = c.get(f"/api/generations/{gid}/download?format=pdf", headers=h)
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF")
    assert c.get(f"/api/generations/{gid}/download?format=docx", headers=h).status_code == 403
    # another user cannot download it
    h2 = signup("b@x.com")
    assert c.get(f"/api/generations/{gid}/download?format=pdf", headers=h2).status_code == 404

    # quota: 3 free generations
    for _ in range(2):
        assert c.post("/api/generate", headers=h, data={"job_text": "Frontend developer " * 5}).status_code == 200
    assert c.post("/api/generate", headers=h, data={"job_text": "Frontend developer " * 5}).status_code == 402

    # upgrade -> docx/tex work, cover letter returned
    with SessionLocal() as db:
        u = db.query(User).filter_by(email="a@x.com").one()
        u.plan = "pro"
        db.commit()
    assert c.get(f"/api/generations/{gid}/download?format=docx", headers=h).content[:2] == b"PK"
    tex = c.get(f"/api/generations/{gid}/download?format=tex", headers=h).text
    assert r"Built X \& Y\_Z 100\% \$5 \#1" in tex  # LaTeX special chars escaped
    r = c.post("/api/generate", headers=h, data={"job_text": "Frontend developer " * 5})
    assert r.status_code == 200 and r.json()["resume"]["cover_letter"]["subject"] == "Bewerbung als FE Dev"


def test_needs_country(monkeypatch):
    h = signup("c@x.com")
    c.post("/api/documents", headers=h, files=[("files", ("cv.txt", io.BytesIO(b"dev"), "text/plain"))])
    c.post("/api/profile/build", headers=h)
    monkeypatch.setattr(ai, "analyze_job", lambda text=None, image=None: {**JOB, "country_code": None})
    r = c.post("/api/generate", headers=h, data={"job_text": "Frontend developer " * 5}).json()
    assert r["needs_country"] is True
    r = c.post("/api/generate", headers=h, data={"job_text": "Frontend developer " * 5, "country_code": "US"}).json()
    assert r["country_code"] == "US"


def test_webhook_and_delete(monkeypatch):
    monkeypatch.setattr(settings, "payments_enabled", True)
    h = signup("d@x.com")
    uid = c.get("/api/me", headers=h).json()["id"]
    sub = {"id": "sub_1", "status": "active", "items": {"data": [{"price": {"id": "price_elite"}}]}}
    ev = {"type": "checkout.session.completed", "data": {"object": {
        "mode": "subscription", "client_reference_id": str(uid), "subscription": "sub_1", "customer": "cus_1"}}}
    monkeypatch.setattr(stripe.Webhook, "construct_event", lambda *a, **k: ev)
    monkeypatch.setattr(stripe.Subscription, "retrieve", lambda _id: sub)
    assert c.post("/api/billing/webhook", content=b"{}", headers={"stripe-signature": "t"}).status_code == 200
    assert c.get("/api/me", headers=h).json()["plan"] == "elite"

    ev = {"type": "customer.subscription.deleted", "data": {"object": {**sub, "customer": "cus_1", "status": "canceled"}}}
    monkeypatch.setattr(stripe.Webhook, "construct_event", lambda *a, **k: ev)
    c.post("/api/billing/webhook", content=b"{}", headers={"stripe-signature": "t"})
    assert c.get("/api/me", headers=h).json()["plan"] == "free"

    def bad(*a, **k):
        raise stripe.SignatureVerificationError("bad", "sig")
    monkeypatch.setattr(stripe.Webhook, "construct_event", bad)
    assert c.post("/api/billing/webhook", content=b"{}", headers={"stripe-signature": "x"}).status_code == 400

    monkeypatch.setattr(stripe.Subscription, "cancel", lambda _id: None)
    assert c.get("/api/me/export", headers=h).status_code == 200
    assert c.delete("/api/me", headers=h).status_code == 204
    assert c.get("/api/me", headers=h).status_code == 401


def _ready_user(email):
    h = signup(email)
    c.post("/api/documents", headers=h, files=[("files", ("cv.txt", io.BytesIO(b"dev"), "text/plain"))])
    c.post("/api/profile/build", headers=h)
    return h


def test_launch_mode_everything_free_and_no_payments():
    assert settings.payments_enabled is False  # default
    assert c.get("/api/config").json()["payments_enabled"] is False
    h = _ready_user("launch@x.com")
    assert c.get("/api/me", headers=h).json()["plan"] == "launch"
    r = c.post("/api/generate", headers=h, data={"job_text": "Frontend developer " * 5}).json()
    assert r["resume"]["cover_letter"]["body"].startswith("Para one") and r["formats"] == ["docx", "pdf", "tex"]
    for fmt in ("pdf", "docx", "tex"):
        assert c.get(f"/api/generations/{r['id']}/download?format={fmt}", headers=h).status_code == 200
    # Stripe is dormant even though test keys are set
    assert c.post("/api/billing/checkout", headers=h, json={"plan": "pro"}).status_code == 503
    assert c.post("/api/billing/webhook", content=b"{}", headers={"stripe-signature": "x"}).status_code == 503
    assert c.get("/api/me", headers=h).json()["resumes_today"] == 1


def test_daily_limits(monkeypatch):
    h = _ready_user("limits@x.com")
    monkeypatch.setattr(settings, "daily_resumes_per_user", 2)
    for _ in range(2):
        assert c.post("/api/generate", headers=h, data={"job_text": "Frontend developer " * 5}).status_code == 200
    r = c.post("/api/generate", headers=h, data={"job_text": "Frontend developer " * 5})
    assert r.status_code == 429 and "per day" in r.json()["detail"]
    # per-user AI cap (profile build counts as one AI call)
    h2 = _ready_user("limits2@x.com")
    monkeypatch.setattr(settings, "daily_ai_calls_per_user", 1)
    assert c.post("/api/profile/build", headers=h2).status_code == 429


def test_free_cover_letter_not_leaked_in_export(monkeypatch):
    monkeypatch.setattr(settings, "payments_enabled", True)
    h = _ready_user("leak@x.com")
    c.post("/api/generate", headers=h, data={"job_text": "Frontend developer " * 5})
    gens = c.get("/api/me/export", headers=h).json()["generations"]
    assert gens and all(g["resume"]["cover_letter"] is None for g in gens)


def test_ip_limits(monkeypatch):
    monkeypatch.setattr(settings, "logins_per_ip_per_15min", 3)
    codes = [c.post("/api/auth/login", json={"email": "nobody@x.com", "password": "password123"}).status_code
             for _ in range(5)]
    assert codes[-1] == 429


def test_cover_letter_downloads_and_rules(monkeypatch):
    h = _ready_user("cover@x.com")
    gid = c.post("/api/generate", headers=h, data={"job_text": "Frontend developer " * 5}).json()["id"]
    pdf = c.get(f"/api/generations/{gid}/download?format=pdf&doc=cover", headers=h)
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF")
    assert c.get(f"/api/generations/{gid}/download?format=docx&doc=cover", headers=h).content[:2] == b"PK"
    tex = c.get(f"/api/generations/{gid}/download?format=tex&doc=cover", headers=h).text
    assert r"Para one \& 100\%." in tex and "Mit freundlichen" in tex and "Foo GmbH" in tex
    assert c.get(f"/api/generations/{gid}/download?format=pdf&doc=bad", headers=h).status_code == 400
    # free paid-plan users get no cover letter file
    monkeypatch.setattr(settings, "payments_enabled", True)
    assert c.get(f"/api/generations/{gid}/download?format=pdf&doc=cover", headers=h).status_code == 403


def test_cover_letter_cleanup_and_prompt():
    from app.services.ai import RESUME_SYSTEM, normalize_cover_letter
    assert "perfect fit" in RESUME_SYSTEM and "dashes" in RESUME_SYSTEM
    r = normalize_cover_letter({"cover_letter": {"body": "I built X \u2014 fast \u2013 and stable", "closing": "Kind regards"}})
    assert "\u2014" not in r["cover_letter"]["body"] and "\u2013" not in r["cover_letter"]["body"]
    assert normalize_cover_letter({"cover_letter": "Old string letter"})["cover_letter"]["body"] == "Old string letter"
    assert normalize_cover_letter({"cover_letter": None})["cover_letter"] is None


def test_demo_needs_no_login_and_no_ai():
    d = c.get("/api/demo").json()
    assert d["profile"]["name"] and d["generation"]["resume"]["cover_letter"]["body"]
    body = d["generation"]["resume"]["cover_letter"]["body"]
    assert "—" not in body and "–" not in body  # demo follows the same style rules
    for doc in ("resume", "cover"):
        for fmt, magic in (("pdf", b"%PDF"), ("docx", b"PK"), ("tex", b"\\documentclass")):
            r = c.get(f"/api/demo/download?format={fmt}&doc={doc}")
            assert r.status_code == 200 and r.content.startswith(magic), (doc, fmt)
    assert c.get("/api/demo/download?format=exe").status_code == 400
    assert c.get("/api/config").json()["ai_enabled"] in (True, False)


def test_demo_only_mode_blocks_personal_data(monkeypatch):
    monkeypatch.setattr(settings, "demo_only", True)
    assert c.get("/api/config").json()["demo_only"] is True
    assert c.post("/api/auth/register", json={"email": "x@demo.com", "password": "password123"}).status_code == 403
    assert c.post("/api/auth/login", json={"email": "x@demo.com", "password": "password123"}).status_code == 403
    assert c.post("/api/documents", files=[("files", ("cv.txt", io.BytesIO(b"x"), "text/plain"))]).status_code == 403
    assert c.post("/api/billing/webhook", content=b"{}").status_code == 403
    assert c.get("/api/demo").status_code == 200
    assert c.get("/api/demo/download?format=pdf&doc=cover").status_code == 200
    assert c.get("/api/health").json() == {"ok": True}
