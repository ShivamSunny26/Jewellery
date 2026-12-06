"""Protected endpoints for setting rates and viewing rate history."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_admin
from app.models.models import Admin
from app.crud.rates import list_rate_history, create_rate
from app.schemas.admin_schemas import AdminRateHistoryItem, AdminRateSet

router = APIRouter(prefix="/admin/rates", tags=["admin-rates"], dependencies=[Depends(get_current_admin)])

@router.get("/history")
def get_rate_history(metal: str = "gold", limit: int = 30, db: Session = Depends(get_db)):
    """Return recent rate changes for the selected metal."""
    if metal not in ("gold", "silver"):
        return []
    return [AdminRateHistoryItem(
        id=row.id, rate_value=float(row.rate_value), unit=row.unit,
        purity_reference=row.purity_reference, is_active=row.is_active,
        set_by_admin_id=row.set_by_admin_id, created_at=row.created_at,
    ) for row in list_rate_history(db, metal, limit)]

@router.post("")
def update_metal_rate(payload: AdminRateSet, db: Session = Depends(get_db), admin: Admin = Depends(get_current_admin)):
    """Make the submitted rate active and retain the previous rate as history."""
    row = create_rate(db, {
        "metal": payload.metal, "rate_value": payload.rate_value,
        "unit": payload.unit, "purity_reference": payload.purity_reference,
    }, admin.id)
    return {"id": row.id, "metal": row.metal, "rate_value": float(row.rate_value), "is_active": row.is_active}
