"""Database lookups and updates for administrator accounts."""
from sqlalchemy.orm import Session

from app.models.models import Admin


def get_admin_by_id(db: Session, admin_id: int):
    """Find an administrator by primary key."""
    return db.query(Admin).filter(Admin.id == admin_id).first()


def get_admin_by_username(db: Session, username: str):
    """Find an administrator by its unique login name."""
    return db.query(Admin).filter(Admin.username == username).first()


def update_admin(db: Session, row: Admin, values: dict):
    """Persist profile or credential fields supplied by an authenticated route."""
    for key, value in values.items():
        setattr(row, key, value)
    db.commit()
    db.refresh(row)
    return row
