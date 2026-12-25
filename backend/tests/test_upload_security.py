API = "/api/v1"


def test_photo_upload_rejects_spoofed_mime_type(admin_client):
    response = admin_client.post(
        f"{API}/admin/ornaments/1/media",
        data={"media_type": "photo"},
        files={"file": ("fake.png", b"this is not a PNG", "image/png")},
    )
    assert response.status_code == 422
    assert "content" in response.json()["detail"].lower()


def test_model_upload_rejects_invalid_glb_signature(admin_client):
    response = admin_client.post(
        f"{API}/admin/ornaments/1/media",
        data={"media_type": "model"},
        files={"file": ("fake.glb", b"not a glb file", "model/gltf-binary")},
    )
    assert response.status_code == 422


def test_photo_upload_rejects_unapproved_content_type(admin_client):
    response = admin_client.post(
        f"{API}/admin/ornaments/1/media",
        data={"media_type": "photo"},
        files={"file": ("payload.svg", b"<svg/>", "image/svg+xml")},
    )
    assert response.status_code == 422
