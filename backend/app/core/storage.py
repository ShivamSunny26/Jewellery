"""Media storage abstraction.

Supports two backends, selected by ``MEDIA_STORAGE_BACKEND``:

* ``local`` (default) - files are written to ``MEDIA_STORAGE_PATH`` and served
  by the FastAPI app from ``/media``.
* ``supabase`` - files are uploaded to a Supabase Storage bucket and served
  from the bucket's public URL.
* ``cloudinary`` - files are uploaded to Cloudinary and served from its CDN.
"""

import httpx
import re

from app.core.config import settings


def _cloudinary_public_id_and_type(url: str) -> tuple[str, str]:
    if "/image/upload/" in url:
        resource_type = "image"
    elif "/raw/upload/" in url:
        resource_type = "raw"
    elif "/video/upload/" in url:
        resource_type = "video"
    else:
        resource_type = "image"

    if "/upload/" not in url:
        return "", resource_type
    after = url.split("/upload/", 1)[1]
    parts = after.split("/", 1)
    if parts and re.match(r"v\d+", parts[0]):
        after = parts[1] if len(parts) > 1 else ""
    public_id = after.rsplit(".", 1)[0] if "." in after else after
    return public_id, resource_type


def backend() -> str:
    return getattr(settings, "MEDIA_STORAGE_BACKEND", "local") or "local"


def is_supabase() -> bool:
    return backend() == "supabase"


def is_cloudinary() -> bool:
    return backend() == "cloudinary"


def _local_url(subdir: str, filename: str) -> str:
    return f"{settings.PUBLIC_BASE_URL}/media/{subdir}/{filename}"


def _supabase_public_url(path: str) -> str:
    base = settings.SUPABASE_URL.rstrip("/")
    bucket = settings.SUPABASE_BUCKET
    return f"{base}/storage/v1/object/public/{bucket}/{path}"


def save_media(subdir: str, filename: str, content: bytes, content_type: str | None = None) -> str:
    """Persist ``content`` and return its public URL."""
    if is_supabase():
        path = f"{subdir}/{filename}"
        base = settings.SUPABASE_URL.rstrip("/")
        bucket = settings.SUPABASE_BUCKET
        key = settings.SUPABASE_KEY
        upload_url = f"{base}/storage/v1/object/{bucket}/{path}"
        headers = {
            "Authorization": f"Bearer {key}",
            "apikey": key,
            "x-upsert": "true",
        }
        if content_type:
            headers["Content-Type"] = content_type
        with httpx.Client(timeout=120.0) as client:
            response = client.post(upload_url, headers=headers, content=content)
            response.raise_for_status()
        return _supabase_public_url(path)

    if is_cloudinary():
        import io

        try:
            import cloudinary
            import cloudinary.uploader
        except ImportError as exc:
            raise RuntimeError(
                "cloudinary package is not installed; add 'cloudinary' to requirements.txt"
            ) from exc

        cloudinary.config(
            cloud_name=settings.CLOUDINARY_CLOUD_NAME,
            api_key=settings.CLOUDINARY_API_KEY,
            api_secret=settings.CLOUDINARY_API_SECRET,
            secure=True,
        )

        resource_type = "image" if subdir in {"photos", "banners"} else "raw"
        ext = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
        public_id = filename.rsplit(".", 1)[0] if "." in filename else filename
        folder = f"{settings.CLOUDINARY_FOLDER}/{subdir}" if settings.CLOUDINARY_FOLDER else subdir

        with io.BytesIO(content) as stream:
            result = cloudinary.uploader.upload(
                stream,
                resource_type=resource_type,
                folder=folder,
                public_id=public_id,
                format=ext or None,
                overwrite=True,
            )
        return result.get("secure_url") or result.get("url")

    dest_dir = settings.MEDIA_STORAGE_PATH / subdir
    dest_dir.mkdir(parents=True, exist_ok=True)
    (dest_dir / filename).write_bytes(content)
    return _local_url(subdir, filename)


def delete_media_file(url: str) -> None:
    """Best-effort deletion of the backing file for ``url``."""
    if not url:
        return

    # Supabase URLs
    if is_supabase() and settings.SUPABASE_URL and url.startswith(settings.SUPABASE_URL):
        base = settings.SUPABASE_URL.rstrip("/")
        bucket = settings.SUPABASE_BUCKET
        key = settings.SUPABASE_KEY
        marker_public = f"/storage/v1/object/public/{bucket}/"
        marker_private = f"/storage/v1/object/{bucket}/"
        relative = None
        for marker in (marker_public, marker_private):
            idx = url.find(marker)
            if idx != -1:
                relative = url[idx + len(marker):].split("?", 1)[0]
                break
        if relative:
            delete_url = f"{base}/storage/v1/object/{bucket}/{relative}"
            try:
                with httpx.Client(timeout=60.0) as client:
                    client.delete(
                        delete_url,
                        headers={"Authorization": f"Bearer {key}", "apikey": key},
                    )
            except Exception:
                pass
        return

    # Cloudinary URLs
    if is_cloudinary() and "res.cloudinary.com" in url:
        try:
            import cloudinary
            import cloudinary.uploader
        except ImportError:
            return
        cloudinary.config(
            cloud_name=settings.CLOUDINARY_CLOUD_NAME,
            api_key=settings.CLOUDINARY_API_KEY,
            api_secret=settings.CLOUDINARY_API_SECRET,
            secure=True,
        )
        public_id, resource_type = _cloudinary_public_id_and_type(url)
        if public_id:
            try:
                cloudinary.uploader.destroy(public_id, resource_type=resource_type)
            except Exception:
                pass
        return

    # Local files
    marker = "/media/"
    idx = url.find(marker)
    if idx == -1:
        return
    relative = url[idx + len(marker):].split("?", 1)[0]
    root = settings.MEDIA_STORAGE_PATH.resolve()
    try:
        target = (root / relative).resolve()
    except (OSError, ValueError):
        return
    if target.is_relative_to(root) and target.is_file():
        try:
            target.unlink()
        except OSError:
            pass