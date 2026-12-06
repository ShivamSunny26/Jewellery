"""Public shop information and admin shop-settings endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.core.deps import get_current_admin
from app.crud.shop_settings import get_or_create_settings, update_settings
from app.schemas.admin_schemas import ShopSettingsUpdate

router = APIRouter(prefix="/shop-settings", tags=["shop-settings"])

@router.get("")
def get_public_settings(db: Session = Depends(get_db)):
    """Return only contact/location fields enabled by the shop owner."""
    row = get_or_create_settings(db)
    return {
        "whatsapp_number": row.whatsapp_number if row.whatsapp_enabled else None,
        "whatsapp_enabled": row.whatsapp_enabled,
        "shop_address": row.shop_address if row.address_enabled else None,
        "maps_url": row.maps_url if row.map_enabled else None,
        "address_enabled": row.address_enabled,
        "map_enabled": row.map_enabled,
    }

@router.get("/admin", dependencies=[Depends(get_current_admin)])
def get_admin_settings(db: Session = Depends(get_db)):
    """Return all settings, including disabled values, to authenticated admins."""
    return get_or_create_settings(db)

@router.put("/admin", dependencies=[Depends(get_current_admin)])
def save_admin_settings(payload: ShopSettingsUpdate, db: Session = Depends(get_db)):
    """Persist the complete settings form submitted by the admin panel."""
    row = get_or_create_settings(db)
    return update_settings(db, row, payload.model_dump())
