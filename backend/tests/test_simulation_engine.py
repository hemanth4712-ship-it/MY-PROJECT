from tests.conftest import auth_headers


def test_simulation_lifecycle_and_reset(client):
    headers = auth_headers(client)

    # Start Scenario A (Flood)
    start_resp = client.post("/api/v1/simulation/start", headers=headers, json={"scenario_key": "flood"})
    assert start_resp.status_code == 201, start_resp.text
    sim = start_resp.json()
    assert sim["status"] == "awaiting_approval"
    order_ids = sim["state_json"]["delivery_order_ids"]
    assert len(order_ids) == 2

    # Pause and Resume
    paused = client.post(f"/api/v1/simulation/{sim['id']}/pause", headers=headers)
    assert paused.status_code == 200
    assert paused.json()["status"] == "paused"

    resumed = client.post(f"/api/v1/simulation/{sim['id']}/resume", headers=headers)
    assert resumed.status_code == 200
    assert resumed.json()["status"] == "awaiting_approval"

    # Cannot step while pending human approval
    blocked_step = client.post(f"/api/v1/simulation/{sim['id']}/step", headers=headers)
    assert blocked_step.status_code == 409

    # Approve all simulated delivery orders
    for oid in order_ids:
        app_resp = client.post(f"/api/v1/deliveries/{oid}/approve", headers=headers, json={"notes": "Sim approve"})
        assert app_resp.status_code == 200

    # Step twice to complete simulation & generate report
    client.post(f"/api/v1/simulation/{sim['id']}/step", headers=headers)
    done = client.post(f"/api/v1/simulation/{sim['id']}/step", headers=headers)
    assert done.status_code == 200
    assert done.json()["status"] == "completed"
    assert done.json()["report_json"]["deliveries_completed"] == 2

    # Start Scenario B (Earthquake) and test reset
    eq = client.post("/api/v1/simulation/start", headers=headers, json={"scenario_key": "earthquake"})
    assert eq.status_code == 201
    reset_resp = client.post(f"/api/v1/simulation/{eq.json()['id']}/reset", headers=headers)
    assert reset_resp.status_code == 200
    assert reset_resp.json()["status"] == "reset"
