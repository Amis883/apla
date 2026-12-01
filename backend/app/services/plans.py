from fastapi import HTTPException

from ..config import settings

ALL_FORMATS = {"pdf", "docx", "tex"}

PLANS = {
    # Used while payments are disabled: everyone gets everything, limited per day (see services/limits.py).
    "launch": {"generations": None, "formats": ALL_FORMATS, "cover_letter": True},
    # Paid-plan rules, active only when PAYMENTS_ENABLED=true.
    "free": {"generations": 3, "formats": {"pdf"}, "cover_letter": False},
    "pro": {"generations": None, "formats": ALL_FORMATS, "cover_letter": True},
    "elite": {"generations": None, "formats": ALL_FORMATS, "cover_letter": True},
}


def plan_name(user) -> str:
    return user.plan if settings.payments_enabled else "launch"


def plan_of(user) -> dict:
    return PLANS.get(plan_name(user), PLANS["free"])


def check_quota(user) -> None:
    limit = plan_of(user)["generations"]
    if limit is not None and user.generations_used >= limit:
        raise HTTPException(402, f"You've used your {limit} free resumes. Upgrade to Pro for unlimited.")


def check_format(user, fmt: str) -> None:
    if fmt not in plan_of(user)["formats"]:
        raise HTTPException(403, f"{fmt.upper()} export requires the Pro plan.")


def for_plan(user, resume: dict) -> dict:
    """Hide what the user's plan does not include (e.g. cover letter on Free)."""
    out = dict(resume)
    if not plan_of(user)["cover_letter"]:
        out["cover_letter"] = None
    return out
