"""Database queries and persistence operations for customer enquiries."""
from sqlalchemy.orm import Session, joinedload

from app.models.models import Enquiry


def create_enquiry(db: Session, values: dict):
    """Persist a newly submitted enquiry."""
    row = Enquiry(**values)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def list_enquiries(db: Session, status: str | None = None):
    """List enquiries newest-first, optionally filtered by workflow status."""
    query = db.query(Enquiry).options(joinedload(Enquiry.ornament))
    if status in ("new", "read", "resolved"):
        query = query.filter(Enquiry.status == status)
    return query.order_by(Enquiry.created_at.desc()).all()


def get_enquiry(db: Session, enquiry_id: int):
    """Find one enquiry by ID."""
    return db.query(Enquiry).filter(Enquiry.id == enquiry_id).first()


def update_enquiry_status(db: Session, row: Enquiry, status: str):
    """Update and persist an enquiry's status."""
    row.status = status
    db.commit()
    db.refresh(row)
    return row
