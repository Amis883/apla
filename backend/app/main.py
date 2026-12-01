import mimetypes
import os
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .config import settings
from .db import Base, engine
from .routers import auth, billing, demo, jobs, profile

if settings.jwt_secret == "change-me" and (os.environ.get("VERCEL") or not settings.database_url.startswith("sqlite")):
    raise RuntimeError("Set a strong JWT_SECRET before running against a real database.")

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Apla API", docs_url="/api/docs", openapi_url="/api/openapi.json")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in settings.cors_origins.split(",") if o.strip()],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"],
)
# In DEMO_ONLY mode only these endpoints answer; everything that would store personal data is closed.
OPEN_IN_DEMO = ("/api/health", "/api/config", "/api/demo", "/api/standards", "/api/docs", "/api/openapi.json")


@app.middleware("http")
async def demo_only_guard(request: Request, call_next):
    path = request.url.path
    if settings.demo_only and path.startswith("/api/") and not path.startswith(OPEN_IN_DEMO):
        return JSONResponse({"detail": "This public version is a demo. Accounts and uploads are switched off."}, status_code=403)
    return await call_next(request)


for r in (auth, profile, jobs, billing, demo):
    app.include_router(r.router, prefix="/api")


@app.get("/api/health")
def health():
    return {"ok": True}


@app.get("/api/config")
def public_config():
    """Non-secret settings the frontend needs."""
    return {"payments_enabled": settings.payments_enabled and not settings.demo_only,
            "demo_only": settings.demo_only,
            "ai_enabled": bool(settings.anthropic_api_key),
            "daily_resumes_per_user": settings.daily_resumes_per_user,
            "max_upload_mb": settings.max_upload_mb}


mimetypes.add_type("application/manifest+json", ".webmanifest")
FRONT = Path(__file__).resolve().parents[2] / "public"
if FRONT.exists() and not os.environ.get("VERCEL"):
    app.mount("/", StaticFiles(directory=FRONT, html=True), name="frontend")
