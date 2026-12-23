from app.core.config import settings

API = "/api/v1"


def login(client, password="admin123"):
    return client.post(
        f"{API}/admin/login",
        json={"username": "admin", "password": password},
    )


def test_admin_requires_auth(client):
    assert client.get(f"{API}/admin/me").status_code == 401
    assert client.get(f"{API}/admin/ornaments").status_code == 401
    assert client.get(f"{API}/admin/stats").status_code == 401


def test_login_rejects_wrong_password(client):
    response = login(client, password="incorrect")
    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid username or password"
    assert "access_token" not in client.cookies


def test_login_rejects_unknown_user(client):
    response = client.post(
        f"{API}/admin/login",
        json={"username": "unknown-admin", "password": "admin123"},
    )
    assert response.status_code == 401
    assert "access_token" not in client.cookies


def test_login_success_sets_http_only_session_and_profile(client):
    response = login(client)
    assert response.status_code == 200
    assert response.json()["username"] == "admin"
    assert response.json()["full_name"] == "Test Admin"
    assert "password_hash" not in response.json()

    cookie = response.headers.get("set-cookie", "").lower()
    assert "httponly" in cookie
    assert "samesite=" in cookie
    assert "domain=" not in cookie  # test session uses a host-only cookie
    assert response.headers["cache-control"] == "no-store"
    assert response.headers.get("X-CSRF-Token")

    profile = client.get(f"{API}/admin/me")
    assert profile.status_code == 200
    assert profile.json()["username"] == "admin"
    assert "access_token" in client.cookies


def test_csrf_bootstrap_returns_session_bound_token(client):
    logged_in = login(client)
    assert logged_in.status_code == 200
    login_csrf = logged_in.headers["X-CSRF-Token"]

    bootstrap = client.get(f"{API}/admin/csrf")
    assert bootstrap.status_code == 200
    assert bootstrap.json()["csrf_token"] == login_csrf
    assert bootstrap.headers["cache-control"] == "no-store"


def test_logout_clears_session(admin_client):
    response = admin_client.post(f"{API}/admin/logout")
    assert response.status_code == 200
    assert response.json() == {"ok": True}
    assert response.headers["cache-control"] == "no-store"
    assert admin_client.get(f"{API}/admin/me").status_code == 401


def test_profile_update_requires_valid_csrf_token(client):
    logged_in = login(client)
    assert logged_in.status_code == 200

    missing = client.put(f"{API}/admin/me", json={"full_name": "Blocked"})
    assert missing.status_code == 403

    invalid = client.put(
        f"{API}/admin/me",
        json={"full_name": "Blocked"},
        headers={"X-CSRF-Token": "not-the-session-token"},
    )
    assert invalid.status_code == 403

    valid = client.put(
        f"{API}/admin/me",
        json={"full_name": "Shop Owner"},
        headers={"X-CSRF-Token": logged_in.headers["X-CSRF-Token"]},
    )
    assert valid.status_code == 200
    assert valid.json()["full_name"] == "Shop Owner"


def test_mutation_rejects_untrusted_origin(client, monkeypatch):
    logged_in = login(client)
    assert logged_in.status_code == 200
    monkeypatch.setattr(settings, "ENV", "production")
    monkeypatch.setattr(settings, "CORS_ORIGINS", ["https://admin.example.com"])

    response = client.put(
        f"{API}/admin/me",
        json={"full_name": "Blocked"},
        headers={
            "Origin": "https://attacker.example",
            "X-CSRF-Token": logged_in.headers["X-CSRF-Token"],
        },
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Untrusted request origin"


def test_change_password_validates_current_and_new_password(admin_client):
    wrong_current = admin_client.post(
        f"{API}/admin/change-password",
        json={"current_password": "wrong", "new_password": "brandnewpass"},
    )
    assert wrong_current.status_code == 400

    same_password = admin_client.post(
        f"{API}/admin/change-password",
        json={"current_password": "admin123", "new_password": "admin123"},
    )
    assert same_password.status_code == 400

    short_password = admin_client.post(
        f"{API}/admin/change-password",
        json={"current_password": "admin123", "new_password": "short"},
    )
    assert short_password.status_code == 422


def test_password_change_revokes_current_session_and_requires_new_login(admin_client):
    changed = admin_client.post(
        f"{API}/admin/change-password",
        json={"current_password": "admin123", "new_password": "brandnewpass"},
    )
    assert changed.status_code == 200
    assert changed.json()["reauthenticate"] is True
    assert admin_client.get(f"{API}/admin/me").status_code == 401

    old_password = login(admin_client, password="admin123")
    assert old_password.status_code == 401

    new_password = login(admin_client, password="brandnewpass")
    assert new_password.status_code == 200


def test_change_password_requires_auth(client):
    response = client.post(
        f"{API}/admin/change-password",
        json={"current_password": "admin123", "new_password": "brandnewpass"},
    )
    assert response.status_code == 401


def test_login_rate_limited(client):
    for _ in range(5):
        response = login(client, password="incorrect")
        assert response.status_code == 401

    limited = login(client)
    assert limited.status_code == 429
