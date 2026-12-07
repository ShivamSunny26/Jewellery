"""Public robots.txt and sitemap.xml endpoints."""
from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session
from app.core.config import settings
from app.core.database import get_db
from app.core.timeutils import utcnow
from app.crud.categories import list_categories
from app.crud.ornaments import list_visible_ornament_ids

router = APIRouter(tags=["seo"])
ROBOTS_TEMPLATE = """User-agent: *
Disallow: /admin
Disallow: /api/
Allow: /

Sitemap: {base}/sitemap.xml
"""

@router.get("/robots.txt")
def robots_txt():
    """Tell crawlers which areas are public and where to find the sitemap."""
    return Response(content=ROBOTS_TEMPLATE.format(base=(settings.FRONTEND_BASE_URL or settings.PUBLIC_BASE_URL).rstrip("/")), media_type="text/plain")

@router.get("/sitemap.xml")
def sitemap_xml(db: Session = Depends(get_db)):
    """Build a sitemap from static pages, categories, and visible ornaments."""
    base = (settings.FRONTEND_BASE_URL or settings.PUBLIC_BASE_URL).rstrip("/")
    paths = ["/", "/rates", "/store", "/enquire"]
    paths.extend(f"/category/{category.slug}" for category in list_categories(db))
    paths.extend(f"/ornament/{ornament_id}" for ornament_id in list_visible_ornament_ids(db))
    today = utcnow().date().isoformat()
    entries = "\n".join(
        f"  <url>\n    <loc>{base}{path}</loc>\n    <lastmod>{today}</lastmod>\n  </url>"
        for path in paths
    )
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n' + '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + entries + "\n</urlset>\n"
    return Response(content=xml, media_type="application/xml")
