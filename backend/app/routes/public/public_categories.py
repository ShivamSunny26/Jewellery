"""Public category listing endpoint."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.crud.categories import list_categories
from app.schemas.schemas import CategoryOut

router = APIRouter(prefix="/categories", tags=["public-categories"])

@router.get("", response_model=list[CategoryOut])
def get_categories(db: Session = Depends(get_db)):
    """Return categories in the order configured by the shop admin."""
    return list_categories(db)
