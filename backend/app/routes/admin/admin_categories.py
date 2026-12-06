"""Protected CRUD endpoints for product categories."""
import re
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_admin
from app.crud.categories import list_categories, get_category, create_category, update_category, category_has_ornaments, delete_category, category_name_exists, category_slug_exists
from app.schemas.admin_schemas import AdminCategoryCreate, AdminCategoryUpdate

router = APIRouter(prefix="/admin/categories", tags=["admin-categories"], dependencies=[Depends(get_current_admin)])

def _slugify(name: str) -> str:
    """Convert a category name into a URL-friendly slug."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "category"

@router.get("")
def get_categories(db: Session = Depends(get_db)):
    """List all categories for the admin interface."""
    return list_categories(db)

@router.post("")
def add_category(payload: AdminCategoryCreate, db: Session = Depends(get_db)):
    """Create a category and ensure its slug is unique."""
    if category_name_exists(db, payload.name):
        raise HTTPException(status_code=400, detail="Category name already exists")
    slug = payload.slug or _slugify(payload.name)
    if category_slug_exists(db, slug):
        slug = _slugify(payload.name) + "-" + str(payload.display_order)
    return create_category(db, {"name": payload.name, "slug": slug, "display_order": payload.display_order})

@router.put("/{category_id}")
def edit_category(category_id: int, payload: AdminCategoryUpdate, db: Session = Depends(get_db)):
    """Update the supplied category fields."""
    row = get_category(db, category_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Category not found")
    return update_category(db, row, payload.model_dump(exclude_unset=True))

@router.delete("/{category_id}")
def remove_category(category_id: int, db: Session = Depends(get_db)):
    """Prevent deletion while ornaments still belong to the category."""
    row = get_category(db, category_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Category not found")
    if category_has_ornaments(db, category_id):
        raise HTTPException(status_code=400, detail="Cannot delete category with ornaments. Move or delete ornaments first.")
    delete_category(db, row)
    return {"ok": True}
