"""Protected endpoints for ornament photo and 3D model uploads."""
import json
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
CHUNK_SIZE = 1024 * 1024


def _validate_content(content: bytes, media_type: str, content_type: str) -> bool:
    if media_type == "photo":
        if content_type == "image/jpeg":
            return content.startswith(b"\xff\xd8\xff")
        if content_type == "image/png":
            return content.startswith(b"\x89PNG\r\n\x1a\n")
        if content_type == "image/webp":
            return len(content) >= 12 and content[:4] == b"RIFF" and content[8:12] == b"WEBP"
    elif media_type == "model":
        if content_type == "model/gltf-binary":
            return len(content) >= 20 and content[:4] == b"glTF" and int.from_bytes(content[4:8], "little") == 2
        if content_type == "model/gltf+json":
            try:
                doc = json.loads(content.decode("utf-8"))
                return isinstance(doc, dict) and doc.get("asset", {}).get("version", "").startswith("2.")
            except (UnicodeDecodeError, json.JSONDecodeError, AttributeError):
                return False
    return False


async def _read_limited(file: UploadFile, max_bytes: int) -> bytes:
    chunks, total = [], 0
    while True:
        chunk = await file.read(CHUNK_SIZE)
        if not chunk:
            break
        total += len(chunk)
        if total > max_bytes:
            raise HTTPException(status_code=413, detail="Uploaded file exceeds the configured size limit")
        chunks.append(chunk)
    return b"".join(chunks)


@router.post("/ornaments/{ornament_id}/media")
async def upload_media(ornament_id: int, media_type: str = Form(...),
                       file: UploadFile = File(...), db: Session = Depends(get_db)):
    ornament = get_ornament(db, ornament_id)
    if ornament is None:
        raise HTTPException(status_code=404, detail="Ornament not found")
    if media_type == "photo":
        allowed, max_mb, subdir = ALLOWED_PHOTO, settings.MAX_PHOTO_MB, "photos"
    elif media_type == "model":
        allowed, max_mb, subdir = ALLOWED_MODEL, settings.MAX_MODEL_MB, "models"
    else:
        raise HTTPException(status_code=422, detail="media_type must be photo or model")
    if file.content_type not in allowed:
        raise HTTPException(status_code=422, detail="Unsupported media content type")

    content = await _read_limited(file, max_mb * 1024 * 1024)
    if not _validate_content(content, media_type, file.content_type):
        raise HTTPException(status_code=422, detail="File content does not match an allowed format")

    filename = f"{uuid.uuid4().hex}{allowed[file.content_type]}"
    public_url = save_media(subdir, filename, content, file.content_type)
    try:
        row = create_media_record(db, ornament_id=ornament_id, media_type=media_type, url=public_url)
        if media_type == "model":
            update_ornament(db, ornament, {"model_url": public_url})
    except Exception:
        delete_media_file(public_url)
        raise
    return {"id": row.id, "media_type": row.media_type, "url": public_url}


@router.delete("/media/{media_id}")
def remove_media(media_id: int, db: Session = Depends(get_db)):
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
