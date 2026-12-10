"""Deterministic V2 recommendation ranking with recency decay and admin controls."""
from datetime import timedelta
from math import exp
from sqlalchemy.orm import Session, joinedload

from app.core.timeutils import utcnow
from app.models.models import (
    Ornament, OrnamentMedia, ProductEvent, Occasion, ProductOccasion,
    RecommendationConfig, RecommendationOverride, RecommendationScore,
)

EVENT_WEIGHTS = {"view": 1.0, "wishlist_add": 5.0, "enquiry": 8.0, "purchase": 10.0}
DEFAULT_CONFIG = {"trending": {"selection_mode": "hybrid", "max_products": 8},
                  "occasions": {"selection_mode": "hybrid", "max_products": 8}}


def _active_overrides(db: Session, slot_key: str):
    now = utcnow()
    rows = db.query(RecommendationOverride).filter(
        RecommendationOverride.slot_key == slot_key,
        (RecommendationOverride.starts_at.is_(None) | (RecommendationOverride.starts_at <= now)),
        (RecommendationOverride.ends_at.is_(None) | (RecommendationOverride.ends_at >= now)),
    ).order_by(RecommendationOverride.priority.desc(), RecommendationOverride.id.asc()).all()
    pinned, excluded = [], set()
    for row in rows:
        if row.action == "exclude":
            excluded.add(row.ornament_id)
        elif row.action == "pin" and row.ornament_id not in excluded:
            pinned.append(row.ornament_id)
    return list(dict.fromkeys(pinned)), excluded


def get_config(db: Session, slot_key: str):
    row = db.query(RecommendationConfig).filter_by(slot_key=slot_key).first()
    if row:
        return row
    default = DEFAULT_CONFIG.get(slot_key, {"selection_mode": "hybrid", "max_products": 8})
    return {"slot_key": slot_key, "selection_mode": default["selection_mode"],
            "is_enabled": True, "max_products": default["max_products"], "min_score": 0}


def _card(row: Ornament):
    photo = next((m.url for m in row.media if m.media_type == "photo"), None)
    return {"id": row.id, "name": row.name, "category": row.category.name if row.category else "",
            "purity": row.purity,
            "approx_weight_grams": float(row.approx_weight_grams) if row.approx_weight_grams is not None else None,
            "thumbnail_url": photo}


def trending(db: Session, limit: int = 8):
    config = get_config(db, "trending")
    enabled = config.is_enabled if isinstance(config, RecommendationConfig) else config["is_enabled"]
    if not enabled:
        return []
    max_products = min(max(limit, 1), int(config.max_products if isinstance(config, RecommendationConfig) else config["max_products"]), 30)
    mode = config.selection_mode if isinstance(config, RecommendationConfig) else config["selection_mode"]
    pinned, excluded = _active_overrides(db, "trending")
    eligible = db.query(Ornament).options(joinedload(Ornament.category), joinedload(Ornament.media)).filter(Ornament.is_visible.is_(True))
    rows = eligible.all()
    by_id = {r.id: r for r in rows}
    pinned_rows = [by_id[i] for i in pinned if i in by_id and i not in excluded]
    if mode == "manual":
        return [_card(r) for r in pinned_rows[:max_products]]
    since = utcnow() - timedelta(days=45)
    events = db.query(ProductEvent).filter(ProductEvent.created_at >= since).all()
    scores = {}
    for event in events:
        if event.ornament_id not in by_id or event.ornament_id in excluded:
            continue
        age_days = max((utcnow() - event.created_at).total_seconds() / 86400, 0)
        weight = EVENT_WEIGHTS.get(event.event_type, 0)
        scores[event.ornament_id] = scores.get(event.ornament_id, 0) + weight * exp(-age_days / 14)
    for row in rows:
        age_days = max((utcnow() - row.created_at).total_seconds() / 86400, 0)
        scores[row.id] = scores.get(row.id, 0) + 2.0 * exp(-age_days / 10)
    min_score = float(config.min_score if isinstance(config, RecommendationConfig) else config["min_score"] or 0)
    ranked = sorted((by_id[i] for i, score in scores.items() if score >= min_score and i not in excluded),
                    key=lambda row: (scores.get(row.id, 0), row.created_at), reverse=True)
    selected = (pinned_rows + [r for r in ranked if r.id not in {p.id for p in pinned_rows}]) if mode == "hybrid" else ranked
    return [_card(r) for r in selected[:max_products]]


def list_occasions(db: Session):
    """Return only occasions that are active and enabled for customer discovery."""
    global_config = get_config(db, "occasions")
    global_enabled = global_config.is_enabled if isinstance(global_config, RecommendationConfig) else global_config["is_enabled"]
    if not global_enabled:
        return []

    disabled_slots = {
        row.slot_key
        for row in db.query(RecommendationConfig).filter(
            RecommendationConfig.slot_key.like("occasion:%"),
            RecommendationConfig.is_enabled.is_(False),
        ).all()
    }
    occasions = db.query(Occasion).filter(Occasion.is_active.is_(True)).order_by(
        Occasion.display_order, Occasion.name
    ).all()
    return [row for row in occasions if f"occasion:{row.slug}" not in disabled_slots]


def occasion_products(db: Session, slug: str, limit: int = 8):
    occasion = db.query(Occasion).filter(Occasion.slug == slug, Occasion.is_active.is_(True)).first()
    if not occasion:
        return None
    # The global occasions switch is a master switch. Each occasion may then
    # override its own mode, enabled state and maximum item count independently.
    global_config = get_config(db, "occasions")
    global_enabled = global_config.is_enabled if isinstance(global_config, RecommendationConfig) else global_config["is_enabled"]
    if not global_enabled:
        return []

    slot_key = f"occasion:{slug}"
    occasion_config = db.query(RecommendationConfig).filter_by(slot_key=slot_key).first()
    config = occasion_config or global_config
    enabled = config.is_enabled if isinstance(config, RecommendationConfig) else config["is_enabled"]
    if not enabled:
        return []
    configured_limit = config.max_products if isinstance(config, RecommendationConfig) else config["max_products"]
    max_products = min(max(limit, 1), int(configured_limit), 30)
    pinned, excluded = _active_overrides(db, slot_key)
    mode = config.selection_mode if isinstance(config, RecommendationConfig) else config["selection_mode"]
    base = db.query(Ornament).options(joinedload(Ornament.category), joinedload(Ornament.media)).join(
        ProductOccasion, ProductOccasion.ornament_id == Ornament.id
    ).filter(ProductOccasion.occasion_id == occasion.id, Ornament.is_visible.is_(True))
    rows = base.filter(~Ornament.id.in_(excluded or {-1})).order_by(
        ProductOccasion.relevance_weight.desc(), Ornament.created_at.desc()
    ).all()
    by_id = {r.id: r for r in rows}
    pinned_rows = [by_id[i] for i in pinned if i in by_id]
    if mode == "manual":
        # Manual means explicit curation only; assigned-but-unpinned products
        # must never leak into the public collection.
        chosen = pinned_rows
    elif mode == "hybrid":
        pinned_ids = {row.id for row in pinned_rows}
        chosen = pinned_rows + [row for row in rows if row.id not in pinned_ids]
    else:  # automatic
        chosen = rows
    return [_card(row) for row in chosen[:max_products]]
