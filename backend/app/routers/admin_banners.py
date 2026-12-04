import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.deps import get_current_admin
from app.core.storage import delete_media_file, save_media
from app.models.models import HomepageBanner
from app.schemas.admin_schemas import HomepageBannerCreate, HomepageBannerUpdate

router = APIRouter(
    prefix="/admin/banners",
    tags=["admin-banners"],
    dependencies=[Depends(get_current_admin)],
)

ALLOWED_IMAGES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}


def _validate_button_link(value):
    if value and not (value.startswith("/") and not value.startswith("//")) and not value.startswith("https://"):
        raise HTTPException(status_code=422, detail="Button link must be a site path or an HTTPS URL.")
    return value


def _banner_out(banner: HomepageBanner):
    return {
        "id": banner.id,
        "title": banner.title,
        "subtitle": banner.subtitle,
        "button_text": banner.button_text,
        "button_link": banner.button_link,
        "image_url": banner.image_url,
        "display_order": banner.display_order,
        "is_active": banner.is_active,
    }


@router.get("")
def list_banners(db: Session = Depends(get_db)):
    rows = db.query(HomepageBanner).order_by(
        HomepageBanner.display_order, HomepageBanner.id
    ).all()
    return [_banner_out(row) for row in rows]


@router.post("")
def create_banner(payload: HomepageBannerCreate, db: Session = Depends(get_db)):
    _validate_button_link(payload.button_link)
    if db.query(HomepageBanner).count() >= 5:
        raise HTTPException(status_code=400, detail="You can create up to 5 homepage banners.")
    banner = HomepageBanner(**payload.model_dump())
    db.add(banner)
    db.commit()
    db.refresh(banner)
    return _banner_out(banner)


@router.put("/{banner_id}")
def update_banner(
    banner_id: int,
    payload: HomepageBannerUpdate,
    db: Session = Depends(get_db),
):
    banner = db.query(HomepageBanner).filter(HomepageBanner.id == banner_id).first()
    if not banner:
        raise HTTPException(status_code=404, detail="Banner not found")
    data = payload.model_dump(exclude_unset=True)
    if "button_link" in data:
        _validate_button_link(data["button_link"])
    for key, value in data.items():
        setattr(banner, key, value)
    db.commit()
    db.refresh(banner)
    return _banner_out(banner)


@router.post("/{banner_id}/image")
async def upload_banner_image(
    banner_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    banner = db.query(HomepageBanner).filter(HomepageBanner.id == banner_id).first()
    if not banner:
        raise HTTPException(status_code=404, detail="Banner not found")
    if file.content_type not in ALLOWED_IMAGES:
        raise HTTPException(status_code=422, detail="Only JPG, PNG, and WEBP images are allowed.")
    content = await file.read()
    max_bytes = settings.MAX_PHOTO_MB * 1024 * 1024
    if len(content) > max_bytes:
        raise HTTPException(status_code=422, detail=f"Image exceeds {settings.MAX_PHOTO_MB}MB.")
    filename = f"{uuid.uuid4().hex}{ALLOWED_IMAGES[file.content_type]}"
    try:
        image_url = save_media("banners", filename, content, file.content_type)
    except Exception as exc:
        raise HTTPException(status_code=502, detail="Image upload failed. Please try again.") from exc
    old_url = banner.image_url
    banner.image_url = image_url
    db.commit()
    db.refresh(banner)
    if old_url:
        delete_media_file(old_url)
    return _banner_out(banner)


@router.delete("/{banner_id}")
def delete_banner(banner_id: int, db: Session = Depends(get_db)):
    banner = db.query(HomepageBanner).filter(HomepageBanner.id == banner_id).first()
    if not banner:
        raise HTTPException(status_code=404, detail="Banner not found")
    image_url = banner.image_url
    db.delete(banner)
    db.commit()
    if image_url:
        delete_media_file(image_url)
    return {"ok": True}
