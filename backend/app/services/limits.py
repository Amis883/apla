"""Simple database-backed rate limits. Works on serverless hosts (no shared memory needed)."""
import hashlib
import random
from datetime import datetime, timedelta, timezone

from fastapi import HTTPException, Request
from sqlalchemy import func
from sqlalchemy.orm import Session

from ..config import settings
from ..models import UsageEvent


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _day_start() -> datetime:
    n = _now()
    return n.replace(hour=0, minute=0, second=0, microsecond=0)


def client_ip_hash(request: Request) -> str:
    """Hash of the client IP (we never store raw IPs)."""
    fwd = request.headers.get("x-forwarded-for", "")
    ip = fwd.split(",")[0].strip() if fwd else (request.client.host if request.client else "unknown")
    return hashlib.sha256(f"{settings.jwt_secret}:{ip}".encode()).hexdigest()


def _count(db: Session, kind: str, since: datetime, user_id=None, ip_hash=None) -> int:
    q = db.query(func.count(UsageEvent.id)).filter(UsageEvent.kind == kind, UsageEvent.created_at >= since)
    if user_id is not None:
        q = q.filter(UsageEvent.user_id == user_id)
    if ip_hash is not None:
        q = q.filter(UsageEvent.ip_hash == ip_hash)
    return q.scalar() or 0


def _record(db: Session, kind: str, n: int = 1, user_id=None, ip_hash=None) -> None:
    for _ in range(n):
        db.add(UsageEvent(kind=kind, user_id=user_id, ip_hash=ip_hash))
    if random.random() < 0.02:  # occasionally prune rows older than 2 days
        db.query(UsageEvent).filter(UsageEvent.created_at < _now() - timedelta(days=2)).delete()
    db.commit()


BUSY = "Apla is very busy today and has reached its daily limit. Please try again tomorrow."


def use_ai(db: Session, user_id: int, n: int = 1) -> None:
    """Call BEFORE making n AI requests. Raises 429 if a daily limit would be exceeded."""
    start = _day_start()
    per_user, glob = settings.daily_ai_calls_per_user, settings.daily_ai_calls_global
    if per_user and _count(db, "ai", start, user_id=user_id) + n > per_user:
        raise HTTPException(429, "You've reached today's limit for AI requests. It resets at midnight (UTC).")
    if glob and _count(db, "ai", start) + n > glob:
        raise HTTPException(429, BUSY)
    _record(db, "ai", n, user_id=user_id)


def check_resume_limit(db: Session, user_id: int) -> None:
    lim = settings.daily_resumes_per_user
    if lim and _count(db, "resume", _day_start(), user_id=user_id) >= lim:
        raise HTTPException(429, f"You can create {lim} resumes per day during the free launch. "
                                 "The limit resets at midnight (UTC).")


def resumes_today(db: Session, user_id: int) -> int:
    return _count(db, "resume", _day_start(), user_id=user_id)


def record_resume(db: Session, user_id: int) -> None:
    _record(db, "resume", user_id=user_id)


def check_ip(db: Session, request: Request, kind: str) -> None:
    """Per-IP limit for signups and login attempts."""
    ip = client_ip_hash(request)
    if kind == "signup":
        lim, since = settings.signups_per_ip_per_hour, _now() - timedelta(hours=1)
    else:
        lim, since = settings.logins_per_ip_per_15min, _now() - timedelta(minutes=15)
    if lim and _count(db, kind, since, ip_hash=ip) >= lim:
        raise HTTPException(429, "Too many attempts. Please wait a few minutes and try again.")
    _record(db, kind, ip_hash=ip)
