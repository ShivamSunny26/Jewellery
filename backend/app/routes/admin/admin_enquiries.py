"""Protected endpoints for managing customer enquiries."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_admin
from app.crud.enquiries import list_enquiries, get_enquiry, update_enquiry_status
from app.schemas.admin_schemas import EnquiryStatusUpdate
from app.schemas.schemas import EnquiryOut

router = APIRouter(prefix="/admin/enquiries", tags=["admin-enquiries"], dependencies=[Depends(get_current_admin)])

@router.get("", response_model=list[EnquiryOut])
def get_enquiries(status: str | None = None, db: Session = Depends(get_db)):
    """List enquiries, optionally filtered by new/read/resolved status."""
    rows = list_enquiries(db, status)
    return [EnquiryOut(
        id=row.id, ornament_id=row.ornament_id,
        ornament_name=row.ornament.name if row.ornament else None,
        customer_name=row.customer_name, customer_phone=row.customer_phone,
        message=row.message, status=row.status, created_at=row.created_at,
    ) for row in rows]

@router.patch("/{enquiry_id}")
def change_enquiry_status(enquiry_id: int, payload: EnquiryStatusUpdate, db: Session = Depends(get_db)):
    """Update one enquiry's workflow status."""
    row = get_enquiry(db, enquiry_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Enquiry not found")
    row = update_enquiry_status(db, row, payload.status)
    return {"id": row.id, "status": row.status}
