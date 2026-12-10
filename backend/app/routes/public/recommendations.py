"""Public recommendation endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.services.recommendation_engine import trending, list_occasions, occasion_products

router = APIRouter(prefix="/recommendations", tags=["recommendations"])

@router.get("/trending")
def get_trending(limit: int = Query(8, ge=1, le=30), db: Session = Depends(get_db)):
    return {"items": trending(db, limit)}

@router.get("/occasions")
def get_occasions(db: Session = Depends(get_db)):
    return [{"id": row.id, "name": row.name, "slug": row.slug,
             "description": row.description, "display_order": row.display_order}
            for row in list_occasions(db)]

@router.get("/occasions/{slug}")
def get_occasion_products(slug: str, limit: int = Query(8, ge=1, le=30), db: Session = Depends(get_db)):
    items = occasion_products(db, slug, limit)
    if items is None:
        raise HTTPException(status_code=404, detail="Occasion not found")
    return {"occasion": slug, "items": items}
