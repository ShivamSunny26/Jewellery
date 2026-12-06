"""Database queries and persistence operations for product categories."""
from sqlalchemy.orm import Session

from app.models.models import Category, Ornament


def list_categories(db: Session):
    """Return categories in their configured display order."""
    return db.query(Category).order_by(Category.display_order, Category.name).all()


def get_category(db: Session, category_id: int):
    """Find a category by its primary key."""
    return db.query(Category).filter(Category.id == category_id).first()


def get_category_by_slug(db: Session, slug: str):
    """Find a category using its public URL slug."""
    return db.query(Category).filter(Category.slug == slug).first()


def create_category(db: Session, values: dict):
    """Create and persist a category."""
    row = Category(**values)
    db.add(row)
    db.commit()
    db.refresh(row)
    return row


def update_category(db: Session, row: Category, values: dict):
    """Apply supplied changes to a category."""
    for key, value in values.items():
        setattr(row, key, value)
    db.commit()
    db.refresh(row)
    return row


def category_has_ornaments(db: Session, category_id: int) -> bool:
    """Check whether ornaments still reference this category."""
    return db.query(Ornament.id).filter(Ornament.category_id == category_id).first() is not None


def delete_category(db: Session, row: Category):
    """Delete a category after its references have been checked by the caller."""
    db.delete(row)
    db.commit()


def category_name_exists(db: Session, name: str) -> bool:
    """Check whether a category name is already taken."""
    return db.query(Category.id).filter(Category.name == name).first() is not None


def category_slug_exists(db: Session, slug: str) -> bool:
    """Check whether a public category slug is already taken."""
    return db.query(Category.id).filter(Category.slug == slug).first() is not None
