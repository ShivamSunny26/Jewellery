"""Protected CRUD endpoints for homepage banners and their image uploads."""
import uuid
from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.core.deps import get_current_admin
from app.core.storage import delete_media_file, save_media
from app.crud.banners import list_banners, get_banner, create_banner, update_banner, delete_banner
from app.models.models import HomepageBanner
from app.schemas.admin_schemas import HomepageBannerCreate, HomepageBannerUpdate

router = APIRouter(prefix="/admin/banners", tags=["admin-banners"], dependencies=[Depends(get_current_admin)])
ALLOWED_IMAGES = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}

def _validate_button_link(value):
    """Allow only local site paths or HTTPS destinations for banner buttons."""
    if value and not (value.startswith("/") and not value.startswith("//")) and not value.startswith("https://"):
        raise HTTPException(status_code=422, detail="Button link must be a site path or an HTTPS URL.")
    return value

def _banner_out(row: HomepageBanner):
    """Keep the admin response shape stable for the existing dashboard."""
    return {"id": row.id, "title": row.title, "subtitle": row.subtitle,
            "button_text": row.button_text, "button_link": row.button_link,
            "image_url": row.image_url, "display_order": row.display_order,
            "is_active": row.is_active}

@router.get("")
def get_banners(db: Session = Depends(get_db)):
    """List all banners, including inactive ones, for administration."""
    return [_banner_out(row) for row in list_banners(db)]

@router.post("")
def add_banner(payload: HomepageBannerCreate, db: Session = Depends(get_db)):
    """Create one of the shop's maximum five homepage banners."""
    _validate_button_link(payload.button_link)
    if len(list_banners(db)) >= 5:
        raise HTTPException(status_code=400, detail="You can create up to 5 homepage banners.")
    return _banner_out(create_banner(db, payload.model_dump()))

@router.put("/{banner_id}")
def edit_banner(banner_id: int, payload: HomepageBannerUpdate, db: Session = Depends(get_db)):
    """Update text, link, order, or visibility without replacing the image."""
    row = get_banner(db, banner_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Banner not found")
    values = payload.model_dump(exclude_unset=True)
    if "button_link" in values:
        _validate_button_link(values["button_link"])
    return _banner_out(update_banner(db, row, values))

@router.post("/{banner_id}/image")
async def upload_banner_image(banner_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Validate and upload an image, then replace the previous image URL."""
    row = get_banner(db, banner_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Banner not found")
    if file.content_type not in ALLOWED_IMAGES:
        raise HTTPException(status_code=422, detail="Only JPG, PNG, and WEBP images are allowed.")
    content = await file.read()
    if len(content) > settings.MAX_PHOTO_MB * 1024 * 1024:
        raise HTTPException(status_code=422, detail=f"Image exceeds {settings.MAX_PHOTO_MB}MB.")
    filename = f"{uuid.uuid4().hex}{ALLOWED_IMAGES[file.content_type]}"
    try:
        image_url = save_media("banners", filename, content, file.content_type)
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Image upload failed. Please try again.") from exc
    old_url = row.image_url
    row = update_banner(db, row, {"image_url": image_url})
    if old_url:
        delete_media_file(old_url)
    return _banner_out(row)

@router.delete("/{banner_id}")
def remove_banner(banner_id: int, db: Session = Depends(get_db)):
    """Delete the banner record and clean up its stored image."""
    row = get_banner(db, banner_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Banner not found")
    image_url = delete_banner(db, row)
    if image_url:
        delete_media_file(image_url)
    return {"ok": True}
