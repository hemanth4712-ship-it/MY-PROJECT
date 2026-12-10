from tests.conftest import auth_headers


def test_seven_agent_orchestration_and_human_approval_gate(client):
    headers = auth_headers(client)
    emergencies = client.get("/api/v1/emergencies", headers=headers).json()
    target_id = emergencies[0]["id"]

    # Run 7-agent pipeline
    exec_resp = client.post(f"/api/v1/agents/orchestrate/{target_id}", headers=headers)
    assert exec_resp.status_code == 200, exec_resp.text
    execution = exec_resp.json()
    assert execution["status"] == "awaiting_approval"
    assert len(execution["messages"]) == 7  # 6 specialized agents + Central Orchestrator

    senders = [m["sender_agent"] for m in execution["messages"]]
    assert senders == [
        "Weather Intelligence",
        "Emergency Analyst",
        "Resource Intelligence",
        "Fleet Intelligence",
        "Route Intelligence",
        "Logistics Coordinator",
        "Central Orchestrator",
    ]

    order_id = execution["unified_plan_json"]["delivery_order_id"]
    order = client.get(f"/api/v1/deliveries/{order_id}", headers=headers).json()
    assert order["status"] == "pending_approval"

    # Cannot advance before human approval
    premature = client.post(f"/api/v1/deliveries/{order_id}/advance", headers=headers)
    assert premature.status_code == 409

    # Human approves dispatch
    approved = client.post(
        f"/api/v1/deliveries/{order_id}/approve",
        headers=headers,
        json={"notes": "Approved by duty commander"},
    )
    assert approved.status_code == 200
    assert approved.json()["status"] == "in_transit"

    # Advance twice to complete delivery
    client.post(f"/api/v1/deliveries/{order_id}/advance", headers=headers)
    final = client.post(f"/api/v1/deliveries/{order_id}/advance", headers=headers)
    assert final.status_code == 200
    assert final.json()["status"] == "delivered"
    assert final.json()["progress_percent"] == 100
