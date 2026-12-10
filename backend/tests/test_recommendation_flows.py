from app.core.database import SessionLocal
from app.models.models import (
    Occasion, ProductEvent, ProductOccasion, RecommendationConfig,
    RecommendationOverride,
)


API = "/api/v1"


def _add_occasion_with_assignments(slug="wedding"):
    db = SessionLocal()
    try:
        occasion = Occasion(name=slug.title(), slug=slug, is_active=True)
        db.add(occasion)
        db.flush()
        db.add_all([
            ProductOccasion(occasion_id=occasion.id, ornament_id=1, relevance_weight=1.0),
            ProductOccasion(occasion_id=occasion.id, ornament_id=2, relevance_weight=0.9),
        ])
        db.commit()
        return occasion.id
    finally:
        db.close()


def test_enquiry_creates_recommendation_event_without_customer_pii(client):
    response = client.post(
        f"{API}/enquiries",
        json={
            "customer_name": "Riya",
            "customer_phone": "9876543210",
            "ornament_id": 1,
            "message": "Please share details",
            "session_id": "anonymous_session_1234",
        },
    )
    assert response.status_code == 201

    db = SessionLocal()
    try:
        event = db.query(ProductEvent).filter_by(event_type="enquiry").one()
        assert event.ornament_id == 1
        assert event.session_id == "anonymous_session_1234"
        assert event.metadata_json is None
    finally:
        db.close()


def test_enquiry_without_session_still_tracks_interest(client):
    response = client.post(
        f"{API}/enquiries",
        json={"customer_name": "Riya", "customer_phone": "9876543210", "ornament_id": 1},
    )
    assert response.status_code == 201

    db = SessionLocal()
    try:
        event = db.query(ProductEvent).filter_by(event_type="enquiry").one()
        assert event.session_id.startswith("enquiry_")
        assert len(event.session_id) >= 16
    finally:
        db.close()


def test_occasion_manual_mode_returns_only_pinned_assigned_products(client):
    _add_occasion_with_assignments()
    db = SessionLocal()
    try:
        db.add(RecommendationConfig(
            slot_key="occasion:wedding", selection_mode="manual",
            is_enabled=True, max_products=8, min_score=0,
        ))
        db.add(RecommendationOverride(
            slot_key="occasion:wedding", ornament_id=1, action="pin", priority=10,
        ))
        db.commit()
    finally:
        db.close()

    response = client.get(f"{API}/recommendations/occasions/wedding")
    assert response.status_code == 200
    assert [item["id"] for item in response.json()["items"]] == [1]


def test_occasion_automatic_mode_returns_all_assigned_visible_products(client):
    _add_occasion_with_assignments(slug="daily-wear")
    db = SessionLocal()
    try:
        db.add(RecommendationConfig(
            slot_key="occasion:daily-wear", selection_mode="automatic",
            is_enabled=True, max_products=8, min_score=0,
        ))
        db.commit()
    finally:
        db.close()

    response = client.get(f"{API}/recommendations/occasions/daily-wear")
    assert response.status_code == 200
    assert [item["id"] for item in response.json()["items"]] == [1]


def test_occasion_hybrid_puts_pinned_products_first(client):
    _add_occasion_with_assignments(slug="festive")
    db = SessionLocal()
    try:
        db.add(RecommendationConfig(
            slot_key="occasion:festive", selection_mode="hybrid",
            is_enabled=True, max_products=8, min_score=0,
        ))
        db.add(RecommendationOverride(
            slot_key="occasion:festive", ornament_id=1, action="pin", priority=20,
        ))
        db.commit()
    finally:
        db.close()

    response = client.get(f"{API}/recommendations/occasions/festive")
    assert response.status_code == 200
    ids = [item["id"] for item in response.json()["items"]]
    assert ids[0] == 1
    assert len(ids) == 1  # hidden assigned product is never exposed


def test_admin_can_manage_occasion_settings_assignments_and_rules(admin_client):
    created = admin_client.post(
        f"{API}/admin/recommendations/occasions",
        json={"name": "Engagement", "is_active": True, "display_order": 2},
    )
    assert created.status_code == 200
    occasion = created.json()
    slug = occasion["slug"]

    config = admin_client.put(
        f"{API}/admin/recommendations/config/occasion:{slug}",
        json={"selection_mode": "manual", "is_enabled": True, "max_products": 4, "min_score": 0},
    )
    assert config.status_code == 200
    assert config.json()["selection_mode"] == "manual"

    assigned = admin_client.put(
        f"{API}/admin/recommendations/occasions/{occasion['id']}/products",
        json={"ornament_ids": [1]},
    )
    assert assigned.status_code == 200
    assert admin_client.get(
        f"{API}/admin/recommendations/occasions/{occasion['id']}/products"
    ).json()["ornament_ids"] == [1]

    rule = admin_client.post(
        f"{API}/admin/recommendations/overrides",
        json={"slot_key": f"occasion:{slug}", "ornament_id": 1, "action": "pin", "priority": 10},
    )
    assert rule.status_code == 200
    rules = admin_client.get(
        f"{API}/admin/recommendations/overrides",
        params={"slot_key": f"occasion:{slug}"},
    )
    assert rules.status_code == 200
    assert len(rules.json()) == 1
    assert rules.json()[0]["ornament_name"] == "Gold Solitaire Ring"

    removed = admin_client.delete(
        f"{API}/admin/recommendations/overrides/{rule.json()['id']}"
    )
    assert removed.status_code == 200

    updated = admin_client.put(
        f"{API}/admin/recommendations/occasions/{occasion['id']}",
        json={"name": "Engagement", "is_active": False, "display_order": 2},
    )
    assert updated.status_code == 200
    public_list = admin_client.get(f"{API}/recommendations/occasions")
    assert all(item["slug"] != slug for item in public_list.json())


def test_override_rejects_unknown_occasion_slot(admin_client):
    response = admin_client.post(
        f"{API}/admin/recommendations/overrides",
        json={"slot_key": "occasion:not-real", "ornament_id": 1, "action": "pin"},
    )
    assert response.status_code == 404



def test_disabled_occasion_is_hidden_from_customer_discovery(client):
    _add_occasion_with_assignments(slug="disabled-event")
    db = SessionLocal()
    try:
        db.add(RecommendationConfig(
            slot_key="occasion:disabled-event", selection_mode="hybrid",
            is_enabled=False, max_products=8, min_score=0,
        ))
        db.commit()
    finally:
        db.close()

    listed = client.get(f"{API}/recommendations/occasions")
    assert listed.status_code == 200
    assert all(item["slug"] != "disabled-event" for item in listed.json())
    products = client.get(f"{API}/recommendations/occasions/disabled-event")
    assert products.status_code == 200
    assert products.json()["items"] == []


def test_global_occasions_switch_hides_all_occasion_sections(client):
    _add_occasion_with_assignments(slug="all-hidden")
    db = SessionLocal()
    try:
        db.add(RecommendationConfig(
            slot_key="occasions", selection_mode="hybrid",
            is_enabled=False, max_products=8, min_score=0,
        ))
        db.commit()
    finally:
        db.close()

    listed = client.get(f"{API}/recommendations/occasions")
    assert listed.status_code == 200
    assert listed.json() == []
    products = client.get(f"{API}/recommendations/occasions/all-hidden")
    assert products.status_code == 200
    assert products.json()["items"] == []



def test_wishlist_add_and_remove_events_are_accepted_and_persisted(client):
    session_id = "wishlist_session_1234"
    for event_type in ("wishlist_add", "wishlist_remove"):
        response = client.post(
            f"{API}/tracking/events",
            json={"ornament_id": 1, "event_type": event_type, "session_id": session_id},
        )
        assert response.status_code == 202
        assert response.json()["accepted"] is True

    db = SessionLocal()
    try:
        events = db.query(ProductEvent).filter_by(
            ornament_id=1, session_id=session_id
        ).order_by(ProductEvent.event_type).all()
        assert {event.event_type for event in events} == {"wishlist_add", "wishlist_remove"}
    finally:
        db.close()


def test_wishlist_tracking_rejects_hidden_products_and_unknown_events(client):
    hidden = client.post(
        f"{API}/tracking/events",
        json={"ornament_id": 2, "event_type": "wishlist_add", "session_id": "wishlist_session_1234"},
    )
    assert hidden.status_code == 404

    unsupported = client.post(
        f"{API}/tracking/events",
        json={"ornament_id": 1, "event_type": "wishlist_clear", "session_id": "wishlist_session_1234"},
    )
    assert unsupported.status_code == 422



def test_wishlist_add_remove_add_are_all_counted_as_state_transitions(client):
    session_id = "wishlist_transition_1234"
    sequence = ("wishlist_add", "wishlist_remove", "wishlist_add")
    for event_type in sequence:
        response = client.post(
            f"{API}/tracking/events",
            json={"ornament_id": 1, "event_type": event_type, "session_id": session_id},
        )
        assert response.status_code == 202

    db = SessionLocal()
    try:
        events = db.query(ProductEvent).filter_by(
            ornament_id=1, session_id=session_id
        ).all()
        assert len(events) == 3
        assert sum(event.event_type == "wishlist_add" for event in events) == 2
        assert sum(event.event_type == "wishlist_remove" for event in events) == 1
    finally:
        db.close()


def test_view_refresh_deduplication_is_kept(client):
    session_id = "view_refresh_session_1234"
    for _ in range(2):
        response = client.post(
            f"{API}/tracking/events",
            json={"ornament_id": 1, "event_type": "view", "session_id": session_id},
        )
        assert response.status_code == 202

    db = SessionLocal()
    try:
        assert db.query(ProductEvent).filter_by(
            ornament_id=1, session_id=session_id, event_type="view"
        ).count() == 1
    finally:
        db.close()


def test_enquiry_without_product_does_not_create_product_event(client):
    response = client.post(
        f"{API}/enquiries",
        json={"customer_name": "Riya", "customer_phone": "9876543210", "message": "General enquiry"},
    )
    assert response.status_code == 201
    db = SessionLocal()
    try:
        assert db.query(ProductEvent).count() == 0
    finally:
        db.close()


def test_enquiry_for_hidden_product_is_rejected_without_persisting(client):
    response = client.post(
        f"{API}/enquiries",
        json={"customer_name": "Riya", "customer_phone": "9876543210", "ornament_id": 2},
    )
    assert response.status_code == 404
    db = SessionLocal()
    try:
        assert db.query(ProductEvent).count() == 0
        from app.models.models import Enquiry
        assert db.query(Enquiry).count() == 0
    finally:
        db.close()


def test_invalid_enquiry_session_id_is_rejected(client):
    response = client.post(
        f"{API}/enquiries",
        json={
            "customer_name": "Riya", "customer_phone": "9876543210",
            "ornament_id": 1, "session_id": "bad",
        },
    )
    assert response.status_code == 422


def test_admin_recommendation_read_routes_require_authentication(client):
    for path in (
        "/admin/recommendations/config",
        "/admin/recommendations/occasions",
        "/admin/recommendations/occasions/1/products",
        "/admin/recommendations/overrides",
    ):
        response = client.get(f"{API}{path}")
        assert response.status_code == 401, (path, response.status_code)


def test_config_rejects_unknown_slot_and_unknown_occasion(admin_client):
    invalid_root = admin_client.put(
        f"{API}/admin/recommendations/config/random-slot",
        json={"selection_mode": "hybrid", "is_enabled": True, "max_products": 8, "min_score": 0},
    )
    assert invalid_root.status_code == 422

    missing_occasion = admin_client.put(
        f"{API}/admin/recommendations/config/occasion:not-real",
        json={"selection_mode": "manual", "is_enabled": True, "max_products": 8, "min_score": 0},
    )
    assert missing_occasion.status_code == 404


def test_manual_occasion_pin_requires_product_assignment(admin_client):
    created = admin_client.post(
        f"{API}/admin/recommendations/occasions",
        json={"name": "Reception", "is_active": True, "display_order": 1},
    )
    assert created.status_code == 200
    slug = created.json()["slug"]

    response = admin_client.post(
        f"{API}/admin/recommendations/overrides",
        json={"slot_key": f"occasion:{slug}", "ornament_id": 1, "action": "pin"},
    )
    assert response.status_code == 422
    assert "Assign this product" in response.json()["detail"]


def test_hidden_product_cannot_be_pinned(admin_client):
    response = admin_client.post(
        f"{API}/admin/recommendations/overrides",
        json={"slot_key": "trending", "ornament_id": 2, "action": "pin"},
    )
    assert response.status_code == 422


def test_occasion_rename_preserves_public_slug_and_config(admin_client):
    created = admin_client.post(
        f"{API}/admin/recommendations/occasions",
        json={"name": "Wedding", "is_active": True, "display_order": 1},
    )
    assert created.status_code == 200
    occasion = created.json()
    original_slug = occasion["slug"]

    config = admin_client.put(
        f"{API}/admin/recommendations/config/occasion:{original_slug}",
        json={"selection_mode": "manual", "is_enabled": True, "max_products": 5, "min_score": 0},
    )
    assert config.status_code == 200

    updated = admin_client.put(
        f"{API}/admin/recommendations/occasions/{occasion['id']}",
        json={"name": "Wedding Collection", "is_active": True, "display_order": 1},
    )
    assert updated.status_code == 200
    assert updated.json()["slug"] == original_slug

    configs = admin_client.get(f"{API}/admin/recommendations/config")
    assert any(
        row["slot_key"] == f"occasion:{original_slug}" and row["selection_mode"] == "manual"
        for row in configs.json()
    )


def test_occasion_manual_and_hybrid_respect_limit_and_exclusion(client):
    _add_occasion_with_assignments(slug="limited-event")
    third_id = None
    db = SessionLocal()
    try:
        # Add another visible product and assign it to the same occasion.
        from app.models.models import Ornament, RecommendationConfig
        third = Ornament(
            category_id=1, name="Gold Pendant", purity="22K",
            approx_weight_grams=3.0, is_visible=True,
        )
        db.add(third)
        db.flush()
        third_id = third.id
        occasion = db.query(Occasion).filter_by(slug="limited-event").one()
        db.add(ProductOccasion(
            occasion_id=occasion.id, ornament_id=third.id, relevance_weight=0.8,
        ))
        db.add(RecommendationConfig(
            slot_key="occasion:limited-event", selection_mode="manual",
            is_enabled=True, max_products=1, min_score=0,
        ))
        db.add_all([
            RecommendationOverride(
                slot_key="occasion:limited-event", ornament_id=1,
                action="pin", priority=20,
            ),
            RecommendationOverride(
                slot_key="occasion:limited-event", ornament_id=third.id,
                action="pin", priority=10,
            ),
            RecommendationOverride(
                slot_key="occasion:limited-event", ornament_id=1,
                action="exclude", priority=30,
            ),
        ])
        db.commit()
    finally:
        db.close()

    response = client.get(f"{API}/recommendations/occasions/limited-event?limit=30")
    assert response.status_code == 200
    assert [item["id"] for item in response.json()["items"]] == [third_id]


def test_trending_manual_mode_returns_only_pinned_visible_products(client):
    db = SessionLocal()
    try:
        from app.models.models import Ornament
        third = Ornament(
            category_id=1, name="Gold Pendant", purity="22K",
            approx_weight_grams=3.0, is_visible=True,
        )
        db.add(third)
        db.flush()
        db.add(RecommendationConfig(
            slot_key="trending", selection_mode="manual",
            is_enabled=True, max_products=1, min_score=0,
        ))
        db.add_all([
            RecommendationOverride(slot_key="trending", ornament_id=1, action="pin", priority=20),
            RecommendationOverride(slot_key="trending", ornament_id=third.id, action="pin", priority=10),
        ])
        db.commit()
    finally:
        db.close()

    response = client.get(f"{API}/recommendations/trending?limit=30")
    assert response.status_code == 200
    assert [item["id"] for item in response.json()["items"]] == [1]


def test_admin_cannot_assign_nonexistent_product_and_existing_assignments_remain(admin_client):
    created = admin_client.post(
        f"{API}/admin/recommendations/occasions",
        json={"name": "Daily Wear", "is_active": True, "display_order": 1},
    )
    occasion_id = created.json()["id"]
    first = admin_client.put(
        f"{API}/admin/recommendations/occasions/{occasion_id}/products",
        json={"ornament_ids": [1]},
    )
    assert first.status_code == 200

    invalid = admin_client.put(
        f"{API}/admin/recommendations/occasions/{occasion_id}/products",
        json={"ornament_ids": [99999]},
    )
    assert invalid.status_code == 422

    current = admin_client.get(
        f"{API}/admin/recommendations/occasions/{occasion_id}/products"
    )
    assert current.json()["ornament_ids"] == [1]



def test_occasion_scheduled_pin_only_activates_inside_its_window(client):
    from datetime import timedelta
    from app.core.timeutils import utcnow

    _add_occasion_with_assignments(slug="scheduled-event")
    db = SessionLocal()
    try:
        now = utcnow()
        db.add(RecommendationConfig(
            slot_key="occasion:scheduled-event", selection_mode="manual",
            is_enabled=True, max_products=8, min_score=0,
        ))
        rule = RecommendationOverride(
            slot_key="occasion:scheduled-event", ornament_id=1, action="pin",
            priority=10, starts_at=now + timedelta(days=1),
            ends_at=now + timedelta(days=2),
        )
        db.add(rule)
        db.commit()
        rule_id = rule.id
    finally:
        db.close()

    before_start = client.get(f"{API}/recommendations/occasions/scheduled-event")
    assert before_start.status_code == 200
    assert before_start.json()["items"] == []

    db = SessionLocal()
    try:
        rule = db.query(RecommendationOverride).filter_by(id=rule_id).one()
        rule.starts_at = utcnow() - timedelta(minutes=5)
        rule.ends_at = utcnow() + timedelta(minutes=5)
        db.commit()
    finally:
        db.close()

    during_window = client.get(f"{API}/recommendations/occasions/scheduled-event")
    assert [item["id"] for item in during_window.json()["items"]] == [1]


def test_trending_ranking_uses_enquiry_weight_above_wishlist(client):
    from app.core.timeutils import utcnow
    from app.models.models import Ornament

    db = SessionLocal()
    try:
        third = Ornament(
            category_id=1, name="Gold Pendant", purity="22K",
            approx_weight_grams=3.0, is_visible=True,
        )
        db.add(third)
        db.flush()
        db.add_all([
            ProductEvent(
                ornament_id=1, event_type="enquiry",
                session_id="ranking_session_0001", created_at=utcnow(),
            ),
            ProductEvent(
                ornament_id=third.id, event_type="wishlist_add",
                session_id="ranking_session_0002", created_at=utcnow(),
            ),
        ])
        db.commit()
        third_id = third.id
    finally:
        db.close()

    response = client.get(f"{API}/recommendations/trending")
    assert response.status_code == 200
    ids = [item["id"] for item in response.json()["items"]]
    assert ids.index(1) < ids.index(third_id)


def test_trending_exclusion_overrides_pin(client):
    db = SessionLocal()
    try:
        db.add_all([
            RecommendationOverride(
                slot_key="trending", ornament_id=1, action="pin", priority=20,
            ),
            RecommendationOverride(
                slot_key="trending", ornament_id=1, action="exclude", priority=10,
            ),
        ])
        db.commit()
    finally:
        db.close()

    response = client.get(f"{API}/recommendations/trending")
    assert response.status_code == 200
    assert 1 not in [item["id"] for item in response.json()["items"]]
