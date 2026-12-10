"""Protected administration for recommendation settings and occasion tags."""
import re
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.timeutils import ist_input_to_utc_naive, utc_iso
from app.core.deps import get_current_admin
from app.models.models import (Admin, Ornament, Occasion, ProductOccasion,
    RecommendationConfig, RecommendationOverride)
from app.services.recommendation_engine import trending

router = APIRouter(prefix="/admin/recommendations", tags=["admin-recommendations"],
                   dependencies=[Depends(get_current_admin)])

class ConfigIn(BaseModel):
    selection_mode: str = "hybrid"
    is_enabled: bool = True
    max_products: int = Field(default=8, ge=1, le=30)
    min_score: float = Field(default=0, ge=0)

class OccasionIn(BaseModel):
    name: str = Field(min_length=2, max_length=80)
    description: str | None = Field(default=None, max_length=500)
    display_order: int = 0
    is_active: bool = True

class OverrideIn(BaseModel):
    slot_key: str = Field(min_length=1, max_length=100)
    ornament_id: int = Field(gt=0)
    action: str
    priority: int = 0
    starts_at: datetime | None = None
    ends_at: datetime | None = None

    @field_validator("starts_at", "ends_at")
    @classmethod
    def normalize_schedule_to_utc(cls, value):
        return ist_input_to_utc_naive(value) if value is not None else None


class OccasionProductsIn(BaseModel):
    ornament_ids: list[int] = Field(max_length=200)

def _slug(name: str):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")

def _timestamp_payload(row):
    return {
        column.name: utc_iso(value) if isinstance(value, datetime) else value
        for column in row.__table__.columns
        for value in [getattr(row, column.name)]
    }


@router.get("/config")
def read_configs(db: Session = Depends(get_db)):
    rows = db.query(RecommendationConfig).order_by(RecommendationConfig.slot_key).all()
    return [_timestamp_payload(row) for row in rows]

@router.put("/config/{slot_key}")
def save_config(slot_key: str, payload: ConfigIn, db: Session = Depends(get_db),
                admin: Admin = Depends(get_current_admin)):
    if payload.selection_mode not in {"automatic", "manual", "hybrid"}:
        raise HTTPException(422, "selection_mode must be automatic, manual or hybrid")
    if slot_key not in {"trending", "occasions"}:
        if not slot_key.startswith("occasion:"):
            raise HTTPException(422, "slot_key must be trending, occasions or occasion:<slug>")
        slug = slot_key.split(":", 1)[1]
        if not slug or not db.query(Occasion.id).filter_by(slug=slug).first():
            raise HTTPException(404, "Occasion not found")
    row = db.query(RecommendationConfig).filter_by(slot_key=slot_key).first()
    if row is None:
        row = RecommendationConfig(slot_key=slot_key)
        db.add(row)
    row.selection_mode = payload.selection_mode
    row.is_enabled = payload.is_enabled
    row.max_products = payload.max_products
    row.min_score = payload.min_score
    row.updated_by = admin.id
    db.commit()
    db.refresh(row)
    return _timestamp_payload(row)

@router.get("/occasions")
def admin_occasions(db: Session = Depends(get_db)):
    return db.query(Occasion).order_by(Occasion.display_order, Occasion.name).all()

@router.post("/occasions")
def create_occasion(payload: OccasionIn, db: Session = Depends(get_db)):
    slug = _slug(payload.name)
    if not slug:
        raise HTTPException(422, "Occasion name must contain letters or numbers")
    if db.query(Occasion).filter((Occasion.slug == slug) | (Occasion.name.ilike(payload.name))).first():
        raise HTTPException(409, "Occasion already exists")
    row = Occasion(name=payload.name.strip(), slug=slug, description=payload.description,
                   display_order=payload.display_order, is_active=payload.is_active)
    db.add(row); db.commit(); db.refresh(row)
    return row

@router.put("/occasions/{occasion_id}")
def update_occasion(occasion_id: int, payload: OccasionIn, db: Session = Depends(get_db)):
    row = db.query(Occasion).filter_by(id=occasion_id).first()
    if not row: raise HTTPException(404, "Occasion not found")
    normalized_name = payload.name.strip()
    if not normalized_name:
        raise HTTPException(422, "Occasion name cannot be blank")
    duplicate = db.query(Occasion).filter(
        Occasion.name.ilike(normalized_name), Occasion.id != occasion_id
    ).first()
    if duplicate:
        raise HTTPException(409, "Occasion name already exists")
    # Slugs are public URLs and are also used as recommendation config/override
    # keys. Keep the original slug stable when the display name is edited.
    row.name=normalized_name; row.description=payload.description
    row.display_order=payload.display_order; row.is_active=payload.is_active
    db.commit(); db.refresh(row)
    return row

@router.get("/occasions/{occasion_id}/products")
def get_assigned_products(occasion_id: int, db: Session = Depends(get_db)):
    """Return the full admin assignment set, independent of public recommendation mode."""
    if not db.query(Occasion.id).filter_by(id=occasion_id).first():
        raise HTTPException(404, "Occasion not found")
    rows = db.query(ProductOccasion.ornament_id).filter_by(occasion_id=occasion_id).order_by(
        ProductOccasion.ornament_id
    ).all()
    return {"occasion_id": occasion_id, "ornament_ids": [row[0] for row in rows]}


@router.put("/occasions/{occasion_id}/products")
def assign_products(occasion_id: int, payload: OccasionProductsIn, db: Session = Depends(get_db),
                    admin: Admin = Depends(get_current_admin)):
    occasion = db.query(Occasion).filter_by(id=occasion_id).first()
    if not occasion: raise HTTPException(404, "Occasion not found")
    ids = list(dict.fromkeys(payload.ornament_ids))
    existing = {r[0] for r in db.query(Ornament.id).filter(Ornament.id.in_(ids)).all()} if ids else set()
    if existing != set(ids): raise HTTPException(422, "One or more products do not exist")
    db.query(ProductOccasion).filter_by(occasion_id=occasion_id).delete(synchronize_session=False)
    db.add_all([ProductOccasion(ornament_id=i, occasion_id=occasion_id, assigned_by=admin.id) for i in ids])
    db.commit()
    return {"occasion_id": occasion_id, "assigned_count": len(ids)}

@router.get("/overrides")
def list_overrides(slot_key: str | None = None, db: Session = Depends(get_db)):
    """List merchandising rules, optionally scoped to one recommendation slot."""
    query = db.query(RecommendationOverride, Ornament.name).join(
        Ornament, Ornament.id == RecommendationOverride.ornament_id
    )
    if slot_key:
        query = query.filter(RecommendationOverride.slot_key == slot_key)
    rows = query.order_by(
        RecommendationOverride.slot_key,
        RecommendationOverride.priority.desc(),
        RecommendationOverride.id.asc(),
    ).all()
    return [
        {**_timestamp_payload(row), "ornament_name": name}
        for row, name in rows
    ]


@router.post("/overrides")
def add_override(payload: OverrideIn, db: Session = Depends(get_db),
                 admin: Admin = Depends(get_current_admin)):
    if payload.action not in {"pin", "exclude"}:
        raise HTTPException(422, "action must be pin or exclude")
    if payload.slot_key != "trending":
        if not payload.slot_key.startswith("occasion:"):
            raise HTTPException(422, "slot_key must be trending or occasion:<slug>")
        slug = payload.slot_key.split(":", 1)[1]
        if not slug or not db.query(Occasion.id).filter_by(slug=slug).first():
            raise HTTPException(404, "Occasion not found")
    if payload.ends_at and payload.starts_at and payload.ends_at <= payload.starts_at:
        raise HTTPException(422, "ends_at must be later than starts_at")
    product = db.query(Ornament).filter_by(id=payload.ornament_id).first()
    if product is None:
        raise HTTPException(404, "Product not found")
    if payload.action == "pin" and not product.is_visible:
        raise HTTPException(422, "Only customer-visible products can be pinned")
    if payload.action == "pin" and payload.slot_key.startswith("occasion:"):
        occasion_id = db.query(Occasion.id).filter_by(
            slug=payload.slot_key.split(":", 1)[1]
        ).scalar()
        assigned = db.query(ProductOccasion.id).filter_by(
            occasion_id=occasion_id, ornament_id=payload.ornament_id
        ).first()
        if not assigned:
            raise HTTPException(422, "Assign this product to the occasion before pinning it")
    row = db.query(RecommendationOverride).filter_by(slot_key=payload.slot_key, ornament_id=payload.ornament_id).first()
    if row is None:
        row = RecommendationOverride(slot_key=payload.slot_key, ornament_id=payload.ornament_id)
        db.add(row)
    row.action=payload.action; row.priority=payload.priority; row.starts_at=payload.starts_at
    row.ends_at=payload.ends_at; row.created_by=admin.id
    db.commit(); db.refresh(row)
    return _timestamp_payload(row)

@router.delete("/overrides/{override_id}")
def remove_override(override_id: int, db: Session = Depends(get_db)):
    row = db.query(RecommendationOverride).filter_by(id=override_id).first()
    if not row: raise HTTPException(404, "Override not found")
    db.delete(row); db.commit()
    return {"ok": True}
