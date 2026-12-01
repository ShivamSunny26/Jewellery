"""Media storage abstraction using Cloudinary or local disk.

Cloudinary is the production media provider. Photos use Cloudinary's image
resource type; GLB/glTF model files use its raw resource type.
"""

from pathlib import Path
from urllib.parse import urlparse
import re

import cloudinary
import cloudinary.uploader

from app.core.config import settings


def backend() -> str:
    return settings.MEDIA_STORAGE_BACKEND or "local"


def is_cloudinary() -> bool:
    return backend() == "cloudinary"


def _local_url(subdir: str, filename: str) -> str:
    return f"{settings.PUBLIC_BASE_URL}/media/{subdir}/{filename}"


def _cloudinary_configured() -> bool:
    return bool(
        settings.CLOUDINARY_CLOUD_NAME
        and settings.CLOUDINARY_API_KEY
        and settings.CLOUDINARY_API_SECRET
    )


def _configure_cloudinary() -> None:
    if not _cloudinary_configured():
        raise RuntimeError(
            "Cloudinary storage selected, but CLOUDINARY_CLOUD_NAME, "
            "CLOUDINARY_API_KEY, and CLOUDINARY_API_SECRET must be configured."
        )
    cloudinary.config(
        cloud_name=settings.CLOUDINARY_CLOUD_NAME,
        api_key=settings.CLOUDINARY_API_KEY,
        api_secret=settings.CLOUDINARY_API_SECRET,
        secure=True,
    )


def save_media(
    subdir: str,
    filename: str,
    content: bytes,
    content_type: str | None = None,
) -> str:
    """Persist media and return its public HTTPS URL."""
    if is_cloudinary():
        _configure_cloudinary()
        resource_type = "image" if subdir == "photos" else "raw"
        public_id = f"{settings.CLOUDINARY_FOLDER}/{subdir}/{Path(filename).stem}"
        result = cloudinary.uploader.upload(
            content,
            public_id=public_id,
            resource_type=resource_type,
            overwrite=True,
            invalidate=True,
            folder=None,
        )
        secure_url = result.get("secure_url")
        if not secure_url:
            raise RuntimeError("Cloudinary upload did not return a secure URL.")
        return secure_url

    dest_dir = settings.MEDIA_STORAGE_PATH / subdir
    dest_dir.mkdir(parents=True, exist_ok=True)
    (dest_dir / filename).write_bytes(content)
    return _local_url(subdir, filename)


def _cloudinary_public_id_and_type(url: str) -> tuple[str, str] | None:
    parsed = urlparse(url)
    if parsed.netloc.lower() not in ("res.cloudinary.com",):
        return None

    path = parsed.path
    resource_type = None
    for candidate in ("image", "raw", "video"):
        marker = f"/{candidate}/upload/"
        if marker in path:
            resource_type = candidate
            path = path.split(marker, 1)[1]
            break
    if not resource_type:
        return None

    # Remove an optional Cloudinary version segment (v123456789).
    path = re.sub(r"^v\\d+/", "", path)
    public_id = path.rsplit(".", 1)[0] if "." in path.rsplit("/", 1)[-1] else path
    return public_id, resource_type


def delete_media_file(url: str) -> None:
    """Best-effort delete of the backing Cloudinary asset or local file."""
    if not url:
        return

    if is_cloudinary():
        asset = _cloudinary_public_id_and_type(url)
        if asset:
            try:
                _configure_cloudinary()
                public_id, resource_type = asset
                cloudinary.uploader.destroy(public_id, resource_type=resource_type)
            except Exception:
                pass
        return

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
