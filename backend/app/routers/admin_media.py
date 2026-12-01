import json
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.storage import delete_media_file, save_media
from app.core.deps import get_current_admin
from app.models.models import Ornament, OrnamentMedia

router = APIRouter(
    prefix="/admin",
    tags=["admin-media"],
    dependencies=[Depends(get_current_admin)],
)

ALLOWED_PHOTO = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}
ALLOWED_MODEL = {
    "model/gltf-binary": ".glb",
    "model/gltf+json": ".gltf",
}


@router.post("/ornaments/{ornament_id}/media")
async def upload_media(
    ornament_id: int,
    media_type: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    o = db.query(Ornament).filter(Ornament.id == ornament_id).first()
    if not o:
        raise HTTPException(status_code=404, detail="Ornament not found")

    if media_type == "photo":
        if file.content_type not in ALLOWED_PHOTO:
            raise HTTPException(
                status_code=422, detail="Only JPG, PNG, WEBP images allowed"
            )
        if (file.size or 0) > settings.MAX_PHOTO_MB * 1024 * 1024:
            raise HTTPException(
                status_code=422, detail=f"Photo exceeds {settings.MAX_PHOTO_MB}MB"
            )
        ext = ALLOWED_PHOTO[file.content_type]
        subdir = "photos"
    elif media_type == "model":
        if file.content_type not in ALLOWED_MODEL:
            raise HTTPException(
                status_code=422, detail="Only GLB/glTF 3D models allowed"
            )
        if (file.size or 0) > settings.MAX_MODEL_MB * 1024 * 1024:
            raise HTTPException(
                status_code=422, detail=f"Model exceeds {settings.MAX_MODEL_MB}MB"
            )
        ext = ALLOWED_MODEL[file.content_type]
        subdir = "models"
    else:
        raise HTTPException(status_code=422, detail="media_type must be photo or model")

    max_bytes = (
        settings.MAX_PHOTO_MB if media_type == "photo" else settings.MAX_MODEL_MB
    ) * 1024 * 1024
    content = await file.read(max_bytes + 1)
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=422,
            detail=f"File exceeds configured {max_bytes // (1024 * 1024)}MB limit",
        )

    # Validate basic file signatures instead of trusting client-supplied MIME types.
    if media_type == "photo":
        valid_signature = (
            (file.content_type == "image/jpeg" and content.startswith(b"\xff\xd8\xff"))
            or (file.content_type == "image/png" and content.startswith(b"\x89PNG\r\n\x1a\n"))
            or (
                file.content_type == "image/webp"
                and len(content) >= 12
                and content[:4] == b"RIFF"
                and content[8:12] == b"WEBP"
            )
        )
        if not valid_signature:
            raise HTTPException(status_code=422, detail="File content does not match image type")
    elif file.content_type == "model/gltf-binary":
        if len(content) < 12 or content[:4] != b"glTF":
            raise HTTPException(status_code=422, detail="Invalid GLB file signature")
        version = int.from_bytes(content[4:8], "little")
        declared_length = int.from_bytes(content[8:12], "little")
        if version != 2 or declared_length != len(content):
            raise HTTPException(status_code=422, detail="Invalid GLB header or length")
    elif file.content_type == "model/gltf+json":
        try:
            gltf = json.loads(content)
        except (json.JSONDecodeError, UnicodeDecodeError):
            raise HTTPException(status_code=422, detail="Invalid glTF JSON")
        if not isinstance(gltf, dict) or not isinstance(gltf.get("asset"), dict):
            raise HTTPException(status_code=422, detail="Invalid glTF document")
        if any(
            isinstance(resource, dict)
            and isinstance(resource.get("uri"), str)
            and not resource["uri"].startswith("data:")
            for section in ("buffers", "images")
            for resource in gltf.get(section, [])
        ):
            raise HTTPException(
                status_code=422,
                detail="External glTF resource URLs are not allowed; embed resources.",
            )

    filename = f"{uuid.uuid4().hex}{ext}"
    public_url = save_media(subdir, filename, content, file.content_type)

    media = OrnamentMedia(
        ornament_id=ornament_id, media_type=media_type, url=public_url
    )
    db.add(media)
    if media_type == "model":
        o.model_url = public_url
    db.commit()
    db.refresh(media)
    return {"id": media.id, "media_type": media.media_type, "url": public_url}


@router.delete("/media/{media_id}")
def delete_media(media_id: int, db: Session = Depends(get_db)):
    media = db.query(OrnamentMedia).filter(OrnamentMedia.id == media_id).first()
    if not media:
        raise HTTPException(status_code=404, detail="Media not found")
    if media.media_type == "model":
        o = db.query(Ornament).filter(Ornament.id == media.ornament_id).first()
        if o and o.model_url == media.url:
            o.model_url = None
    url = media.url
    db.delete(media)
    db.commit()
    delete_media_file(url)
    return {"ok": True}
