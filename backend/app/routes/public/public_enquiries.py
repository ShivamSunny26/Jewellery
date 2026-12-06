"""Public endpoint for customer enquiries."""
from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.rate_limit import limiter
from app.crud.ornaments import get_public_ornament
from app.crud.enquiries import create_enquiry
from app.schemas.schemas import EnquiryCreate

router = APIRouter(prefix="/enquiries", tags=["public-enquiries"])

@router.post("", status_code=status.HTTP_201_CREATED)
def submit_enquiry(payload: EnquiryCreate, request: Request, db: Session = Depends(get_db)):
    """Validate the optional ornament, rate-limit spam, and save the enquiry."""
    client_ip = request.client.host if request.client else "unknown"
    limiter.check(f"enquiry:{client_ip}", limit=5, window_seconds=60)
    if payload.ornament_id is not None:
        # Enquiries may only reference ornaments currently visible to customers.
        ornament = get_public_ornament(db, payload.ornament_id)
        if ornament is None:
            raise HTTPException(status_code=404, detail="Ornament not found")
    row = create_enquiry(db, {
        "ornament_id": payload.ornament_id,
        "customer_name": payload.customer_name.strip(),
        "customer_phone": payload.customer_phone.strip(),
        "message": payload.message,
        "status": "new",
    })
    return {"id": row.id}
