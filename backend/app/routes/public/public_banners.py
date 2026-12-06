"""Public homepage banner endpoint."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.crud.banners import list_banners

router = APIRouter(prefix="/banners", tags=["public-banners"])

@router.get("")
def get_active_banners(db: Session = Depends(get_db)):
    """Expose only active banners that have an uploaded image."""
    rows = list_banners(db, active_only=True)
    return [{
        "id": row.id, "title": row.title, "subtitle": row.subtitle,
        "button_text": row.button_text, "button_link": row.button_link,
        "image_url": row.image_url, "display_order": row.display_order,
    } for row in rows]
