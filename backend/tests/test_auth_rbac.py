from tests.conftest import auth_headers


def test_login_and_rbac_enforcement(client):
    # Unauthenticated request rejected
    unauth = client.get("/api/v1/emergencies")
    assert unauth.status_code == 401

    # Viewer can read emergencies, cannot create emergencies or view admin user list
    viewer_hdr = auth_headers(client, "viewer@resq.ai", "ResqView!2026")
    list_resp = client.get("/api/v1/emergencies", headers=viewer_hdr)
    assert list_resp.status_code == 200
    assert len(list_resp.json()) >= 3

    create_denied = client.post(
        "/api/v1/emergencies",
        headers=viewer_hdr,
        json={
            "title": "Blocked Test",
            "disaster_category": "flood",
            "location_name": "Test",
            "latitude": 13.0,
            "longitude": 80.2,
            "affected_people": 50,
            "food_required": 40,
            "water_required": 50,
            "medicine_required": 10,
        },
    )
    assert create_denied.status_code == 403

    # Admin can access /auth/users
    admin_hdr = auth_headers(client)
    users_resp = client.get("/api/v1/auth/users", headers=admin_hdr)
    assert users_resp.status_code == 200
    assert len(users_resp.json()) == 3
