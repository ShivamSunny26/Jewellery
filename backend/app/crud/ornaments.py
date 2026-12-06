"""Database queries and persistence operations for jewellery ornaments."""
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.models.models import Category, Ornament

PUBLIC_SORTS = {
    "newest": (Ornament.created_at.desc(), Ornament.id.desc()),
    "oldest": (Ornament.created_at.asc(), Ornament.id.asc()),
    "name": (Ornament.name.asc(),),
    "weight_asc": (Ornament.approx_weight_grams.asc(), Ornament.id.asc()),
    "weight_desc": (Ornament.approx_weight_grams.desc(), Ornament.id.desc()),
}


def get_ornament(db: Session, ornament_id: int, *, with_relations: bool = False):
    """Find one ornament and optionally preload its category and media."""
    query = db.query(Ornament)
    if with_relations:
        query = query.options(
            joinedload(Ornament.category),
            joinedload(Ornament.media),
        )
    return query.filter(Ornament.id == ornament_id).first()


def list_ornaments(
    db: Session, *, visible=None, search: str | None = None, limit: int = 200
):
    """List admin catalogue items with optional visibility and text filters."""
    query = db.query(Ornament).options(
        joinedload(Ornament.category),
        joinedload(Ornament.media),
    )
    if visible is not None:
        query = query.filter(Ornament.is_visible.is_(visible))
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(Ornament.name.ilike(term), Ornament.description.ilike(term))
        )
    return (
        query.order_by(Ornament.created_at.desc())
        .limit(min(max(limit, 1), 500))
        .all()
    )


def create_ornament(db: Session, values: dict):
    """Insert an ornament and return the database-generated fields."""
    row = Ornament(**values)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def update_ornament(db: Session, row: Ornament, values: dict):
    """Update only the supplied fields on an existing ornament."""
    for key, value in values.items():
        setattr(row, key, value)
    db.commit()
    db.refresh(row)
    return row


def delete_ornament(db: Session, row: Ornament) -> list[str]:
    """Delete an ornament and return media URLs for external file cleanup."""
    media_urls = [media.url for media in row.media]
    db.delete(row)
    db.commit()
    return media_urls


def list_public_purities(db: Session) -> list[str]:
    """Return unique purity labels used by visible ornaments."""
    rows = (
        db.query(Ornament.purity)
        .filter(Ornament.is_visible.is_(True), Ornament.purity.isnot(None))
        .distinct()
        .all()
    )
    return sorted({value.strip() for (value,) in rows if value and value.strip()})


def get_public_ornament_page(
    db: Session, *, category_slug=None, search=None, purity=None,
    sort="newest", page=1, page_size=12,
):
    """Return one filtered page of visible ornaments and its total row count."""
    query = db.query(Ornament).filter(Ornament.is_visible.is_(True))
    if category_slug:
        category = db.query(Category).filter(Category.slug == category_slug).first()
        if category is None:
            return None, 0
        query = query.filter(Ornament.category_id == category.id)
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(Ornament.name.ilike(term), Ornament.description.ilike(term))
        )
    if purity:
        query = query.filter(Ornament.purity.ilike(purity.strip()))

    total = query.count()
    rows = (
        query.options(joinedload(Ornament.media), joinedload(Ornament.category))
        .order_by(*PUBLIC_SORTS[sort])
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
    return rows, total


def get_public_ornament(db: Session, ornament_id: int):
    """Return one customer-visible ornament with category and media preloaded."""
    return (
        db.query(Ornament)
        .options(joinedload(Ornament.media), joinedload(Ornament.category))
        .filter(Ornament.id == ornament_id, Ornament.is_visible.is_(True))
        .first()
    )


def list_visible_ornament_ids(db: Session) -> list[int]:
    """Return IDs used when generating public sitemap entries."""
    rows = (
        db.query(Ornament.id)
        .filter(Ornament.is_visible.is_(True))
        .all()
    )
    return [row[0] for row in rows]
