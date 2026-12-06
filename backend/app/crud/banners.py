"""Database queries and persistence operations for homepage banners."""
from sqlalchemy.orm import Session

from app.models.models import HomepageBanner


def list_banners(db: Session, *, active_only: bool = False):
    """Return banners in display order; public results are limited to five."""
    query = db.query(HomepageBanner)
    if active_only:
        query = query.filter(
            HomepageBanner.is_active.is_(True),
            HomepageBanner.image_url.isnot(None),
        )
    query = query.order_by(HomepageBanner.display_order, HomepageBanner.id)
    return query.limit(5).all() if active_only else query.all()


def get_banner(db: Session, banner_id: int):
    """Find a banner by ID."""
    return db.query(HomepageBanner).filter(HomepageBanner.id == banner_id).first()


def create_banner(db: Session, values: dict):
    """Create a banner and return the persisted row."""
    row = HomepageBanner(**values)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def update_banner(db: Session, row: HomepageBanner, values: dict):
    """Apply supplied banner changes."""
    for key, value in values.items():
        setattr(row, key, value)
    db.commit()
    db.refresh(row)
    return row


def delete_banner(db: Session, row: HomepageBanner):
    """Delete a banner and return its old image URL for storage cleanup."""
    image_url = row.image_url
    db.delete(row)
    db.commit()
    return image_url
