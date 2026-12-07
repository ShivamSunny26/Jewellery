from app.core.database import SessionLocal
from app.models.models import ShopSettings


API = "/api/v1"


def test_admin_shop_settings_creates_singleton_row(admin_client, db):
    response = admin_client.get(f"{API}/shop-settings/admin")
    assert response.status_code == 200
    assert response.json()["id"] == 1
    assert response.json()["whatsapp_enabled"] is False

    rows = db.query(ShopSettings).all()
    assert len(rows) == 1


def test_whatsapp_number_is_normalized_and_exposed_when_enabled(admin_client):
    saved = admin_client.put(
        f"{API}/shop-settings/admin",
        json={
            "whatsapp_number": "08935823361",
            "whatsapp_enabled": True,
            "shop_address": "",
            "maps_url": "",
            "address_enabled": False,
            "map_enabled": False,
        },
    )
    assert saved.status_code == 200, saved.text
    assert saved.json()["whatsapp_number"] == "918935823361"
    assert saved.json()["whatsapp_enabled"] is True

    public = admin_client.get(f"{API}/shop-settings")
    assert public.status_code == 200
    assert public.json()["whatsapp_number"] == "918935823361"
    assert public.json()["whatsapp_enabled"] is True

    homepage = admin_client.post(
        "/graphql",
        json={
            "query": "{ homepage { shopSettings { whatsappNumber whatsappEnabled } } }"
        },
    )
    assert homepage.status_code == 200, homepage.text
    settings = homepage.json()["data"]["homepage"]["shopSettings"]
    assert settings["whatsappNumber"] == "918935823361"
    assert settings["whatsappEnabled"] is True


def test_clearing_whatsapp_number_disables_public_contact(admin_client):
    saved = admin_client.put(
        f"{API}/shop-settings/admin",
        json={
            "whatsapp_number": "   ",
            "whatsapp_enabled": True,
            "shop_address": "",
            "maps_url": "",
            "address_enabled": False,
            "map_enabled": False,
        },
    )
    assert saved.status_code == 200, saved.text
    assert saved.json()["whatsapp_number"] is None
    assert saved.json()["whatsapp_enabled"] is False

    public = admin_client.get(f"{API}/shop-settings").json()
    assert public["whatsapp_number"] is None
    assert public["whatsapp_enabled"] is False

def test_homepage_creates_default_shop_settings_when_row_is_missing(client, db):
    response = client.post(
        "/graphql",
        json={
            "query": "{ homepage { shopSettings { whatsappNumber whatsappEnabled } } }"
        },
    )
    assert response.status_code == 200, response.text
    settings = response.json()["data"]["homepage"]["shopSettings"]
    assert settings["whatsappNumber"] is None
    assert settings["whatsappEnabled"] is False

    row = db.query(ShopSettings).filter(ShopSettings.id == 1).first()
    assert row is not None
