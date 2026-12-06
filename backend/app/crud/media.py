"""Database persistence helpers for ornament media metadata."""
from sqlalchemy.orm import Session

from app.models.models import OrnamentMedia


def create_media_record(db: Session, *, ornament_id: int, media_type: str, url: str):
    """Create a media row after the binary upload succeeds."""
    row = OrnamentMedia(ornament_id=ornament_id, media_type=media_type, url=url)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def get_media_record(db: Session, media_id: int):
    """Find an uploaded media record by ID."""
    return db.query(OrnamentMedia).filter(OrnamentMedia.id == media_id).first()


def delete_media_record(db: Session, row: OrnamentMedia):
    """Delete media metadata and return the storage URL for file cleanup."""
    url = row.url
    db.delete(row)
    db.commit()
    return url
