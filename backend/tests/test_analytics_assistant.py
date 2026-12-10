from tests.conftest import auth_headers


def test_analytics_exports_routes_and_command_ai(client):
    headers = auth_headers(client)

    # Analytics overview & charts
    overview = client.get("/api/v1/analytics/overview", headers=headers)
    assert overview.status_code == 200
    assert overview.json()["available_warehouses"] == 4

    charts = client.get("/api/v1/analytics/charts", headers=headers)
    assert charts.status_code == 200
    assert len(charts.json()["supply_distribution"]) == 6

    # CSV and PDF exports
    csv_resp = client.get("/api/v1/analytics/export/csv", headers=headers)
    assert csv_resp.status_code == 200
    assert "RESQ AI Operational Report" in csv_resp.text

    pdf_resp = client.get("/api/v1/analytics/export/pdf", headers=headers)
    assert pdf_resp.status_code == 200
    assert pdf_resp.content.startswith(b"%PDF")

    # Route recommendation avoiding Adyar Causeway closure
    route_resp = client.post(
        "/api/v1/routes/recommend",
        headers=headers,
        json={"origin_lat": 13.0068, "origin_lon": 80.2206, "dest_lat": 13.0150, "dest_lon": 80.2700},
    )
    assert route_resp.status_code == 200
    assert "safety_disclaimer" in route_resp.json()

    # RESQ Command AI grounded responses
    ai_resp = client.post(
        "/api/v1/assistant/chat",
        headers=headers,
        json={"message": "Which warehouse has available drinking water and how many vehicles are available?"},
    )
    assert ai_resp.status_code == 200
    body = ai_resp.json()
    assert "get_available_vehicles" in body["used_tools"]
    assert "WH-" in body["reply"]
