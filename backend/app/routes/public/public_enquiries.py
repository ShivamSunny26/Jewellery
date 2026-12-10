"""Public endpoint for customer enquiries and recommendation signals."""
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.rate_limit import limiter
from app.core.timeutils import utcnow
from app.crud.ornaments import get_public_ornament
from app.models.models import Enquiry, ProductEvent
from app.schemas.schemas import EnquiryCreate

router = APIRouter(prefix="/enquiries", tags=["public-enquiries"])


@router.post("", status_code=status.HTTP_201_CREATED)
def submit_enquiry(payload: EnquiryCreate, request: Request, db: Session = Depends(get_db)):
    """Save an enquiry and its product-interest event in one database transaction."""
    client_ip = request.client.host if request.client else "unknown"
    limiter.check(f"enquiry:{client_ip}", limit=5, window_seconds=60)

    if payload.ornament_id is not None:
        # Enquiries may only reference ornaments currently visible to customers.
        ornament = get_public_ornament(db, payload.ornament_id)
        if ornament is None:
            raise HTTPException(status_code=404, detail="Ornament not found")

    row = Enquiry(
        ornament_id=payload.ornament_id,
        customer_name=payload.customer_name.strip(),
        customer_phone=payload.customer_phone.strip(),
        message=payload.message,
        status="new",
    )
    db.add(row)
    try:
        db.flush()
        if payload.ornament_id is not None:
            # Keep recommendation analytics privacy-minimised: no name, phone or message
            # is copied into event metadata. The event is committed with the enquiry.
            session_id = payload.session_id or f"enquiry_{row.id:012d}"
            db.add(ProductEvent(
                ornament_id=payload.ornament_id,
                event_type="enquiry",
                session_id=session_id,
                created_at=utcnow(),
                metadata_json=None,
            ))
        db.commit()
        db.refresh(row)
    except Exception:
        db.rollback()
        raise
    return {"id": row.id}
