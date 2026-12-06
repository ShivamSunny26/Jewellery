"""Database queries and persistence operations for the singleton shop settings."""
from sqlalchemy.orm import Session

from app.models.models import ShopSettings


def get_or_create_settings(db: Session) -> ShopSettings:
    """Return settings row ID 1, creating the default row when absent."""
    row = db.query(ShopSettings).filter(ShopSettings.id == 1).first()
    if row is None:
        row = ShopSettings(id=1)
        db.add(row)
        db.commit()
        db.refresh(row)
    return row


def update_settings(db: Session, row: ShopSettings, values: dict):
    """Apply and persist supplied shop settings."""
    for key, value in values.items():
        setattr(row, key, value)
    db.commit()
    db.refresh(row)
    return row
