from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.models import HomepageBanner

router = APIRouter(prefix="/banners", tags=["public-banners"])


@router.get("")
def list_active_banners(db: Session = Depends(get_db)):
    rows = (
        db.query(HomepageBanner)
        .filter(HomepageBanner.is_active == True, HomepageBanner.image_url.isnot(None))
        .order_by(HomepageBanner.display_order, HomepageBanner.id)
        .limit(5)
        .all()
    )
    return [
        {
            "id": row.id,
            "title": row.title,
            "subtitle": row.subtitle,
            "button_text": row.button_text,
            "button_link": row.button_link,
            "image_url": row.image_url,
            "display_order": row.display_order,
        }
        for row in rows
    ]
