from tests.conftest import auth_headers


def test_inventory_allocation_bounds_and_transactions(client):
    headers = auth_headers(client)
    items = client.get("/api/v1/inventory", headers=headers).json()
    assert len(items) >= 24

    target = items[0]
    avail = target["available_quantity"]

    # Over-allocation must fail with 409 Conflict
    over = client.post(
        "/api/v1/inventory/allocate",
        headers=headers,
        json={"inventory_item_id": target["id"], "quantity": avail + 500, "notes": "Over limit test"},
    )
    assert over.status_code == 409

    # Valid reservation reduces available_quantity & logs transaction
    ok = client.post(
        "/api/v1/inventory/allocate",
        headers=headers,
        json={"inventory_item_id": target["id"], "quantity": 50, "notes": "Valid reserve"},
    )
    assert ok.status_code == 200
    assert ok.json()["reserved_quantity"] == target["reserved_quantity"] + 50
    assert ok.json()["available_quantity"] == avail - 50

    # Restock increases stock_quantity
    restock = client.post(
        f"/api/v1/inventory/{target['id']}/adjust",
        headers=headers,
        json={"transaction_type": "restock", "quantity": 100, "notes": "Emergency replenishment"},
    )
    assert restock.status_code == 200
    assert restock.json()["stock_quantity"] == target["stock_quantity"] + 100

    txns = client.get("/api/v1/inventory/transactions", headers=headers).json()
    assert len(txns) >= 2
