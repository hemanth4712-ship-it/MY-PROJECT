from tests.conftest import auth_headers


def test_vehicle_crud_and_history(client):
    headers = auth_headers(client)

    created = client.post(
        "/api/v1/vehicles",
        headers=headers,
        json={
            "vehicle_code": "VEH-TRK-99",
            "name": "Rapid Relief Carrier 99",
            "vehicle_type": "cargo_truck",
            "capacity_units": 2000,
            "current_location": "Chennai Staging Yard",
            "latitude": 13.05,
            "longitude": 80.22,
        },
    )
    assert created.status_code == 201
    vid = created.json()["id"]

    updated = client.patch(
        f"/api/v1/vehicles/{vid}",
        headers=headers,
        json={"capacity_units": 2200, "current_location": "Guindy Hub"},
    )
    assert updated.status_code == 200
    assert updated.json()["capacity_units"] == 2200

    hist = client.get(f"/api/v1/vehicles/{vid}/history", headers=headers)
    assert hist.status_code == 200
    assert len(hist.json()) >= 2

    deleted = client.delete(f"/api/v1/vehicles/{vid}", headers=headers)
    assert deleted.status_code == 204
