"""Protected CRUD endpoints for the jewellery catalogue."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_admin
from app.core.storage import delete_media_file
from app.crud.ornaments import get_ornament, list_ornaments, create_ornament, update_ornament, delete_ornament
from app.models.models import Ornament
from app.schemas.admin_schemas import AdminOrnamentCreate, AdminOrnamentUpdate, VisibilityUpdate

router = APIRouter(prefix="/admin/ornaments", tags=["admin-ornaments"], dependencies=[Depends(get_current_admin)])

def _out(row: Ornament):
    """Serialize an ornament and its media for the existing admin UI."""
    return {
        "id": row.id, "category_id": row.category_id,
        "category": row.category.name if row.category else "",
        "name": row.name, "description": row.description, "purity": row.purity,
        "approx_weight_grams": float(row.approx_weight_grams) if row.approx_weight_grams is not None else None,
        "making_charge_note": row.making_charge_note, "is_visible": row.is_visible,
        "model_url": row.model_url,
        "photos": [media.url for media in row.media if media.media_type == "photo"],
        "media": [{"id": media.id, "media_type": media.media_type, "url": media.url, "sort_order": media.sort_order} for media in row.media],
    }

@router.get("")
def get_ornaments(q: str | None = None, visible: bool | None = None, limit: int = 200, db: Session = Depends(get_db)):
    """List ornaments for the admin catalogue with optional search/visibility filters."""
    rows = list_ornaments(db, visible=visible, search=q, limit=limit)
    return [_out(row) for row in rows]

@router.post("")
def add_ornament(payload: AdminOrnamentCreate, db: Session = Depends(get_db)):
    """Create a catalogue record; media is uploaded through the media route."""
    row = create_ornament(db, payload.model_dump())
    row = get_ornament(db, row.id, with_relations=True)
    return _out(row)

@router.get("/{ornament_id}")
def get_ornament_detail(ornament_id: int, db: Session = Depends(get_db)):
    """Return one ornament with its category and attached media."""
    row = get_ornament(db, ornament_id, with_relations=True)
    if row is None:
        raise HTTPException(status_code=404, detail="Ornament not found")
    return _out(row)

@router.put("/{ornament_id}")
def edit_ornament(ornament_id: int, payload: AdminOrnamentUpdate, db: Session = Depends(get_db)):
    """Update only fields included in the request body."""
    row = get_ornament(db, ornament_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Ornament not found")
    row = update_ornament(db, row, payload.model_dump(exclude_unset=True))
    return _out(get_ornament(db, row.id, with_relations=True))

@router.patch("/{ornament_id}/visibility")
def change_visibility(ornament_id: int, payload: VisibilityUpdate, db: Session = Depends(get_db)):
    """Show or hide an ornament without deleting it."""
    row = get_ornament(db, ornament_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Ornament not found")
    row = update_ornament(db, row, {"is_visible": payload.is_visible})
    return {"id": row.id, "is_visible": row.is_visible}

@router.delete("/{ornament_id}")
def remove_ornament(ornament_id: int, db: Session = Depends(get_db)):
    """Delete an ornament and remove its associated stored media files."""
    row = get_ornament(db, ornament_id, with_relations=True)
    if row is None:
        raise HTTPException(status_code=404, detail="Ornament not found")
    urls = delete_ornament(db, row)
    for url in urls:
        delete_media_file(url)
    return {"ok": True}
