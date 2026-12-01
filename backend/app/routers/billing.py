import stripe
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from ..auth import current_user
from ..config import settings
from ..db import get_db
from ..models import User
from ..schemas import CheckoutIn

router = APIRouter(tags=["billing"])


def _stripe():
    """Payments are switched off unless PAYMENTS_ENABLED=true and Stripe keys are set."""
    if not (settings.payments_enabled and settings.stripe_secret_key):
        raise HTTPException(503, "Paid plans are coming soon.")
    stripe.api_key = settings.stripe_secret_key


def price_ids() -> dict:
    return {"pro": settings.stripe_price_pro, "elite": settings.stripe_price_elite}


def plan_for_price(price_id: str | None) -> str | None:
    return next((p for p, pid in price_ids().items() if pid and pid == price_id), None)


def cancel_subscription(user: User) -> None:
    if not (settings.stripe_secret_key and user.stripe_subscription_id):
        return
    try:
        stripe.api_key = settings.stripe_secret_key
        stripe.Subscription.cancel(user.stripe_subscription_id)
    except stripe.StripeError:
        pass  # account deletion must not be blocked by Stripe errors


@router.post("/billing/checkout")
def checkout(body: CheckoutIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    _stripe()
    price = price_ids().get(body.plan)
    if not price:
        raise HTTPException(400, "Unknown plan.")
    if not user.stripe_customer_id:
        cust = stripe.Customer.create(email=user.email, metadata={"user_id": str(user.id)})
        user.stripe_customer_id = cust.id
        db.commit()
    session = stripe.checkout.Session.create(
        mode="subscription",
        customer=user.stripe_customer_id,
        line_items=[{"price": price, "quantity": 1}],
        client_reference_id=str(user.id),
        subscription_data={"metadata": {"user_id": str(user.id)}},
        allow_promotion_codes=True,
        success_url=f"{settings.frontend_url}/?checkout=success",
        cancel_url=f"{settings.frontend_url}/#s3",
    )
    return {"url": session.url}


@router.post("/billing/portal")
def portal(user: User = Depends(current_user)):
    _stripe()
    if not user.stripe_customer_id:
        raise HTTPException(400, "No billing account yet.")
    s = stripe.billing_portal.Session.create(customer=user.stripe_customer_id, return_url=settings.frontend_url)
    return {"url": s.url}


@router.post("/billing/webhook")
async def webhook(request: Request, db: Session = Depends(get_db)):
    """Stripe is the source of truth for plans. Verified by signature."""
    _stripe()
    payload = await request.body()
    try:
        event = stripe.Webhook.construct_event(payload, request.headers.get("stripe-signature", ""),
                                               settings.stripe_webhook_secret)
    except (ValueError, stripe.SignatureVerificationError):
        raise HTTPException(400, "Invalid signature")

    obj = event["data"]["object"]
    kind = event["type"]

    if kind == "checkout.session.completed" and obj.get("mode") == "subscription":
        user = db.get(User, int(obj["client_reference_id"])) if obj.get("client_reference_id") else None
        if user:
            sub = stripe.Subscription.retrieve(obj["subscription"])
            _apply_subscription(user, sub)
            user.stripe_customer_id = obj.get("customer") or user.stripe_customer_id
            db.commit()

    elif kind in ("customer.subscription.created", "customer.subscription.updated", "customer.subscription.deleted"):
        user = db.query(User).filter(User.stripe_customer_id == obj.get("customer")).first()
        if user:
            _apply_subscription(user, obj)
            db.commit()

    return {"received": True}


def _apply_subscription(user: User, sub) -> None:
    items = sub["items"]["data"]
    plan = plan_for_price(items[0]["price"]["id"]) if items else None
    active = sub["status"] in ("active", "trialing", "past_due")
    user.stripe_subscription_id = sub["id"]
    user.plan = plan if (active and plan) else "free"
