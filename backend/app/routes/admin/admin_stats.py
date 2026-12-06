"""Protected endpoint exposing aggregated admin dashboard statistics."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_admin
from app.crud.dashboard import get_dashboard_stats

router = APIRouter(prefix="/admin", tags=["admin-stats"], dependencies=[Depends(get_current_admin)])

@router.get("/stats")
def dashboard_stats(db: Session = Depends(get_db)):
    """Return catalogue counts, enquiry trends, popular categories, and rates."""
    return get_dashboard_stats(db)
