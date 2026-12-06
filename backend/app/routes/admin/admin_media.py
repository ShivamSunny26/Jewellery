"""Protected endpoints for ornament photo and 3D model uploads."""
import uuid
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.core.deps import get_current_admin
from app.core.storage import delete_media_file, save_media
from app.crud.media import create_media_record, get_media_record, delete_media_record
from app.crud.ornaments import get_ornament, update_ornament

router = APIRouter(prefix="/admin", tags=["admin-media"], dependencies=[Depends(get_current_admin)])
ALLOWED_PHOTO = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
ALLOWED_MODEL = {"model/gltf-binary": ".glb", "model/gltf+json": ".gltf"}

@router.post("/ornaments/{ornament_id}/media")
async def upload_media(ornament_id: int, media_type: str = Form(...),
                       file: UploadFile = File(...), db: Session = Depends(get_db)):
    """Validate the uploaded file, store it, and create its database record."""
    ornament = get_ornament(db, ornament_id)
    if ornament is None:
        raise HTTPException(status_code=404, detail="Ornament not found")
    if media_type == "photo":
        allowed, max_mb, subdir = ALLOWED_PHOTO, settings.MAX_PHOTO_MB, "photos"
        error = "Only JPG, PNG, WEBP images allowed"
    elif media_type == "model":
        allowed, max_mb, subdir = ALLOWED_MODEL, settings.MAX_MODEL_MB, "models"
        error = "Only GLB/glTF 3D models allowed"
    else:
        raise HTTPException(status_code=422, detail="media_type must be photo or model")
    if file.content_type not in allowed:
        raise HTTPException(status_code=422, detail=error)
    content = await file.read()
    if len(content) > max_mb * 1024 * 1024:
        label = "Photo" if media_type == "photo" else "Model"
        raise HTTPException(status_code=422, detail=f"{label} exceeds {max_mb}MB")
    filename = f"{uuid.uuid4().hex}{allowed[file.content_type]}"
    public_url = save_media(subdir, filename, content, file.content_type)
    row = create_media_record(db, ornament_id=ornament_id, media_type=media_type, url=public_url)
    if media_type == "model":
        update_ornament(db, ornament, {"model_url": public_url})
    return {"id": row.id, "media_type": row.media_type, "url": public_url}

@router.delete("/media/{media_id}")
def remove_media(media_id: int, db: Session = Depends(get_db)):
    """Delete media metadata, clear a linked model URL, and remove the stored file."""
    row = get_media_record(db, media_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Media not found")
    if row.media_type == "model":
        ornament = get_ornament(db, row.ornament_id)
        if ornament and ornament.model_url == row.url:
            update_ornament(db, ornament, {"model_url": None})
    url = delete_media_record(db, row)
    delete_media_file(url)
    return {"ok": True}
