from tests.conftest import auth_headers


def test_emergency_crud_and_search(client):
    headers = auth_headers(client, "operator@resq.ai", "ResqOps!2026")

    created = client.post(
        "/api/v1/emergencies",
        headers=headers,
        json={
            "title": "Adyar Hospital Backup Power & Water",
            "disaster_category": "flood",
            "location_name": "Adyar, Chennai",
            "latitude": 13.0012,
            "longitude": 80.2565,
            "affected_people": 340,
            "food_required": 260,
            "water_required": 400,
            "medicine_required": 180,
            "description": "Urgent potable water and insulin/trauma kits needed.",
            "priority": "critical",
        },
    )
    assert created.status_code == 201
    em = created.json()
    assert em["request_code"].startswith("EMR-")

    search = client.get("/api/v1/emergencies?search=Adyar", headers=headers)
    assert search.status_code == 200
    assert any(item["id"] == em["id"] for item in search.json())

    updated = client.patch(
        f"/api/v1/emergencies/{em['id']}",
        headers=headers,
        json={"affected_people": 390, "priority": "critical"},
    )
    assert updated.status_code == 200
    assert updated.json()["affected_people"] == 390

    deleted = client.delete(f"/api/v1/emergencies/{em['id']}", headers=headers)
    assert deleted.status_code == 204
