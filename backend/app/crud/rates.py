"""Database queries and persistence operations for gold and silver rates."""
from sqlalchemy.orm import Session

from app.models.models import Rate


def get_active_rate(db: Session, metal: str):
    """Return the active rate for a metal, or None if no rate is configured."""
    return db.query(Rate).filter(Rate.metal == metal, Rate.is_active.is_(True)).first()


def list_rate_history(db: Session, metal: str | None = None, limit: int = 30):
    """Return recent rate records, optionally filtered by metal."""
    query = db.query(Rate)
    if metal:
        query = query.filter(Rate.metal == metal)
    return query.order_by(Rate.created_at.desc()).limit(min(max(limit, 1), 100)).all()


def create_rate(db: Session, values: dict, admin_id: int):
    """Deactivate the previous rate for this metal and save the new active rate."""
    db.query(Rate).filter(
        Rate.metal == values["metal"], Rate.is_active.is_(True)
    ).update({"is_active": False})
    row = Rate(**values, is_active=True, set_by_admin_id=admin_id)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def list_rate_history_since(db: Session, cutoff):
    """Return rate records created on or after a timestamp, oldest first."""
    return db.query(Rate).filter(Rate.created_at >= cutoff).order_by(Rate.created_at.asc()).all()
