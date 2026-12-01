from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session, object_session

from ..auth import create_token, current_user, hash_password, verify_password
from ..db import get_db
from ..models import User
from ..schemas import Credentials
from ..services.limits import check_ip, resumes_today
from ..services.plans import for_plan, plan_name

router = APIRouter(tags=["auth"])


def user_out(u: User) -> dict:
    db = object_session(u)
    return {"id": u.id, "email": u.email, "plan": plan_name(u), "generations_used": u.generations_used,
            "resumes_today": resumes_today(db, u.id) if db else 0,
            "has_profile": u.profile is not None}


@router.post("/auth/register", status_code=201)
def register(body: Credentials, request: Request, db: Session = Depends(get_db)):
    check_ip(db, request, "signup")
    email = body.email.lower()
    if db.query(User).filter(User.email == email).first():
        raise HTTPException(409, "An account with this email already exists.")
    u = User(email=email, password_hash=hash_password(body.password))
    db.add(u)
    db.commit()
    return {"token": create_token(u.id), "user": user_out(u)}


@router.post("/auth/login")
def login(body: Credentials, request: Request, db: Session = Depends(get_db)):
    check_ip(db, request, "login")
    u = db.query(User).filter(User.email == body.email.lower()).first()
    if not u or not verify_password(body.password, u.password_hash):
        raise HTTPException(401, "Incorrect email or password.")
    return {"token": create_token(u.id), "user": user_out(u)}


@router.get("/me")
def me(user: User = Depends(current_user)):
    return user_out(user)


@router.get("/me/export")
def export_my_data(user: User = Depends(current_user)):
    """GDPR Art. 20 - data portability."""
    return {
        "account": {"email": user.email, "plan": plan_name(user), "created_at": user.created_at.isoformat()},
        "documents": [{"filename": d.filename, "text": d.text} for d in user.documents],
        "profile": user.profile.data if user.profile else None,
        "generations": [{"id": g.id, "job": g.job, "resume": for_plan(user, g.resume)} for g in user.generations],
    }


@router.delete("/me", status_code=204)
def delete_account(user: User = Depends(current_user), db: Session = Depends(get_db)):
    """GDPR Art. 17 - erasure. Also cancels the Stripe subscription."""
    from .billing import cancel_subscription

    cancel_subscription(user)
    db.delete(user)
    db.commit()
