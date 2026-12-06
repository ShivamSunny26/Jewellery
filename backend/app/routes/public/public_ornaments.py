"""Public ornament catalogue, detail, filtering, and pagination endpoints."""
import math
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.crud.ornaments import list_public_purities, get_public_ornament_page, get_public_ornament
from app.models.models import Ornament
from app.schemas.schemas import OrnamentCard, OrnamentDetail, OrnamentList

router = APIRouter(prefix="/ornaments", tags=["public-ornaments"])

SORT_PATTERN = "^(newest|oldest|name|weight_asc|weight_desc)$"

def _card(row: Ornament) -> OrnamentCard:
    """Convert an ORM ornament into the compact public catalogue card."""
    thumbnail = next((media.url for media in row.media if media.media_type == "photo"), None)
    return OrnamentCard(
        id=row.id, name=row.name, category=row.category.name if row.category else "",
        purity=row.purity,
        approx_weight_grams=float(row.approx_weight_grams) if row.approx_weight_grams is not None else None,
        thumbnail_url=thumbnail,
    )

@router.get("/purities", response_model=list[str])
def get_purities(db: Session = Depends(get_db)):
    """Return the purity filters currently available in the public catalogue."""
    return list_public_purities(db)

@router.get("", response_model=OrnamentList)
def get_ornaments(category: Optional[str] = None, q: Optional[str] = None,
                  purity: Optional[str] = None,
                  sort: str = Query("newest", pattern=SORT_PATTERN),
                  page: int = Query(1, ge=1), page_size: int = Query(12, ge=1, le=60),
                  db: Session = Depends(get_db)):
    """Return a paginated catalogue page using validated filter parameters."""
    rows, total = get_public_ornament_page(
        db, category_slug=category, search=q, purity=purity,
        sort=sort, page=page, page_size=page_size,
    )
    if rows is None:
        return OrnamentList(items=[], total=0, page=page, page_size=page_size, pages=0)
    return OrnamentList(items=[_card(row) for row in rows], total=total,
                        page=page, page_size=page_size,
                        pages=math.ceil(total / page_size) if total else 0)

@router.get("/{ornament_id}", response_model=OrnamentDetail)
def get_ornament_detail(ornament_id: int, db: Session = Depends(get_db)):
    """Return public details only when the ornament is visible to customers."""
    row = get_public_ornament(db, ornament_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Ornament not found")
    return OrnamentDetail(
        id=row.id, name=row.name, category=row.category.name if row.category else "",
        description=row.description, purity=row.purity,
        approx_weight_grams=float(row.approx_weight_grams) if row.approx_weight_grams is not None else None,
        making_charge_note=row.making_charge_note, model_url=row.model_url,
        photos=[media.url for media in row.media if media.media_type == "photo"],
    )
