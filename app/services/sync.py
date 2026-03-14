from sqlalchemy.orm import Session
from app.models import Customer, Activity
from app.services.crm_client import fetch_customers
from app.services.support_client import fetch_tickets


def upsert_customer(db: Session, raw: dict):
    """Insert customer if not exists, update if already there."""
    customer_id = raw.get("id")
    if not customer_id:
        return None  # skip malformed records

    existing = db.query(Customer).filter(Customer.id == customer_id).first()

    if existing:
        existing.name = raw.get("name", existing.name)
        existing.email = raw.get("email", existing.email)
        return existing
    else:
        customer = Customer(
            id=customer_id,
            name=raw.get("name", "Unknown"),
            email=raw.get("email", ""),
        )
        db.add(customer)
        return customer


def upsert_activity(db: Session, raw: dict):
    """Insert activity if not exists. Posts use 'userId' not 'id'."""
    activity_id = raw.get("id")
    customer_id = raw.get("userId")

    if not activity_id or not customer_id:
        return None  # YOUR GAP: what else might you want to validate here?

    existing = db.query(Activity).filter(Activity.id == activity_id).first()
    if existing:
        return existing  # already synced, skip

    activity = Activity(
        id=activity_id,
        customer_id=customer_id,
        type="ticket",
        title=raw.get("title", "No title"),
        content=raw.get("body", ""),
        source="support",
    )
    db.add(activity)
    return activity


async def run_sync(db: Session):
    """Main sync function — called by the /sync endpoint."""
    results = {"customers": 0, "activities": 0, "errors": []}

    raw_customers = await fetch_customers()
    for raw in raw_customers:
        try:
            upsert_customer(db, raw)
            results["customers"] += 1
        except Exception as e:
            results["errors"].append(f"Customer error: {e}")

    db.commit()

    raw_tickets = await fetch_tickets()
    for raw in raw_tickets:
        try:
            upsert_activity(db, raw)
            results["activities"] += 1
        except Exception as e:
            results["errors"].append(f"Activity error: {e}")

    db.commit()
    return results