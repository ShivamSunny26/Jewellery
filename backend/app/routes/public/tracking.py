"""Privacy-minimised public event collection."""
import json
import re
from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.timeutils import utcnow
from app.core.rate_limit import limiter
from app.models.models import Ornament, ProductEvent

router = APIRouter(prefix="/tracking", tags=["recommendation-tracking"])
SESSION_PATTERN = re.compile(r"^[A-Za-z0-9_-]{16,64}$")
ALLOWED_EVENTS = {"view", "wishlist_add", "wishlist_remove"}

class EventIn(BaseModel):
    ornament_id: int = Field(gt=0)
    event_type: str
    session_id: str = Field(min_length=16, max_length=64)

@router.post("/events", status_code=202)
def track_event(payload: EventIn, request: Request, db: Session = Depends(get_db)):
    client_ip = request.client.host if request.client else "unknown"
    limiter.check(f"recommendation-event:{client_ip}", limit=60, window_seconds=60)
    if payload.event_type not in ALLOWED_EVENTS:
        raise HTTPException(status_code=422, detail="Unsupported event type")
    if not SESSION_PATTERN.fullmatch(payload.session_id):
        raise HTTPException(status_code=422, detail="Invalid session identifier")
    ornament = db.query(Ornament.id).filter(Ornament.id == payload.ornament_id, Ornament.is_visible.is_(True)).first()
    if not ornament:
        raise HTTPException(status_code=404, detail="Product not found")
    # Product detail refreshes should not inflate view counts. Wishlist events,
    # however, represent state transitions: add -> remove -> add is three real
    # actions, so never collapse repeated wishlist event types in a time window.
    is_duplicate_view = False
    if payload.event_type == "view":
        is_duplicate_view = db.query(ProductEvent.id).filter(
            ProductEvent.ornament_id == payload.ornament_id,
            ProductEvent.session_id == payload.session_id,
            ProductEvent.event_type == "view",
            ProductEvent.created_at >= utcnow() - timedelta(seconds=30),
        ).first() is not None
    if not is_duplicate_view:
        db.add(ProductEvent(ornament_id=payload.ornament_id, event_type=payload.event_type,
                            session_id=payload.session_id, metadata_json=None))
        db.commit()
    return {"accepted": True}
