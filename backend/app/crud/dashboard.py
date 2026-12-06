"""Read-only database queries used by the admin dashboard."""
from collections import defaultdict
from datetime import timedelta
from sqlalchemy import func
from sqlalchemy.orm import Session, joinedload
from app.core.timeutils import utcnow
from app.models.models import Category, Enquiry, Ornament, OrnamentMedia, Rate

def get_dashboard_stats(db: Session) -> dict:
    """Build the admin dashboard summary from catalogue, enquiry, and rate data."""
    now = utcnow()
    today = now.date()
    status_counts = dict(db.query(Enquiry.status, func.count(Enquiry.id)).group_by(Enquiry.status).all())
    last_30 = now - timedelta(days=30)
    recent_rows = db.query(Enquiry.created_at).filter(Enquiry.created_at >= last_30).all()
    per_day = defaultdict(int)
    for (created_at,) in recent_rows:
        per_day[created_at.date()] += 1
    enquiries_per_day = [
        {"date": (today - timedelta(days=i)).isoformat(), "count": per_day.get(today - timedelta(days=i), 0)}
        for i in range(29, -1, -1)
    ]
    recent_enquiries = db.query(Enquiry).options(joinedload(Enquiry.ornament)).order_by(Enquiry.created_at.desc()).limit(5).all()
    top_categories = [
        {"name": name, "count": count}
        for name, count in db.query(Category.name, func.count(Ornament.id))
        .outerjoin(Ornament, Ornament.category_id == Category.id)
        .group_by(Category.id, Category.name)
        .order_by(func.count(Ornament.id).desc()).limit(5).all()
    ]
    def rate_summary(metal: str):
        row = db.query(Rate).filter(Rate.metal == metal, Rate.is_active.is_(True)).first()
        if row is None:
            return None
        return {"rate_value": float(row.rate_value), "unit": row.unit,
                "purity_reference": row.purity_reference,
                "updated_at": row.created_at.isoformat() if row.created_at else None}
    def count(model, *filters):
        return db.query(func.count(model.id)).filter(*filters).scalar() or 0
    return {
        "ornaments": {"total": count(Ornament), "visible": count(Ornament, Ornament.is_visible.is_(True)),
                      "hidden": count(Ornament, Ornament.is_visible.is_(False))},
        "categories": count(Category),
        "media": {"photos": count(OrnamentMedia, OrnamentMedia.media_type == "photo"),
                  "models": count(OrnamentMedia, OrnamentMedia.media_type == "model")},
        "enquiries": {"new": status_counts.get("new", 0), "read": status_counts.get("read", 0),
                      "resolved": status_counts.get("resolved", 0), "total": sum(status_counts.values()),
                      "last_7_days": count(Enquiry, Enquiry.created_at >= now - timedelta(days=7))},
        "rates": {"gold": rate_summary("gold"), "silver": rate_summary("silver")},
        "enquiries_per_day": enquiries_per_day,
        "top_categories": top_categories,
        "recent_enquiries": [
            {"id": row.id, "customer_name": row.customer_name, "customer_phone": row.customer_phone,
             "ornament_name": row.ornament.name if row.ornament else None, "status": row.status,
             "created_at": row.created_at.isoformat() if row.created_at else None}
            for row in recent_enquiries
        ],
    }
