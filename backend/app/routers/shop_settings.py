from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_admin
from app.models.models import ShopSettings
from app.schemas.admin_schemas import ShopSettingsUpdate

router = APIRouter(prefix="/shop-settings", tags=["shop-settings"])


def get_or_create_settings(db: Session) -> ShopSettings:
    settings = db.query(ShopSettings).filter(ShopSettings.id == 1).first()
    if settings is None:
        settings = ShopSettings(id=1)
        db.add(settings)
        db.commit()
        db.refresh(settings)
    return settings


@router.get("")
def public_settings(db: Session = Depends(get_db)):
    return get_or_create_settings(db)


@router.put("/admin", dependencies=[Depends(get_current_admin)])
def update_settings(payload: ShopSettingsUpdate, db: Session = Depends(get_db)):
    settings = get_or_create_settings(db)
    for key, value in payload.model_dump().items():
        setattr(settings, key, value)
    db.commit()
    db.refresh(settings)
    return settings
